from __future__ import annotations

import re
from typing import Any

from psycopg import Connection
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from catalog_models import AgentQuery, AgentStatusUpdate, AgentWrite


def _slugify(value: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return base or "unknown"


def _internal_email(name: str) -> str:
    return f"{_slugify(name)}@internal.local"


def _ensure_team(conn: Connection, team_name: str) -> int:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.teams (name)
            VALUES (%s)
            ON CONFLICT (name) DO UPDATE SET updated_at = NOW()
            RETURNING id
            """,
            (team_name.strip(),),
        )
        return int(cur.fetchone()["id"])


def _ensure_user(conn: Connection, display_name: str, email: str | None, team_id: int) -> int:
    resolved_email = (email or _internal_email(display_name)).strip().lower()
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.users (email, display_name, team_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (email) DO UPDATE
            SET display_name = EXCLUDED.display_name,
                team_id = EXCLUDED.team_id,
                updated_at = NOW()
            RETURNING id
            """,
            (resolved_email, display_name.strip(), team_id),
        )
        return int(cur.fetchone()["id"])


def _ensure_role_user(conn: Connection, display_name: str, email: str | None, team_name: str, role_name: str) -> int:
    team_id = _ensure_team(conn, team_name)
    user_id = _ensure_user(conn, display_name, email, team_id)
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE agent_catalog.users
            SET role_name = %s,
                updated_at = NOW()
            WHERE id = %s
            """,
            (role_name, user_id),
        )
    return user_id


def _ensure_category(conn: Connection, category_name: str) -> int:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.categories (name)
            VALUES (%s)
            ON CONFLICT (name) DO NOTHING
            RETURNING id
            """,
            (category_name.strip(),),
        )
        row = cur.fetchone()
        if row:
            return int(row["id"])
        cur.execute("SELECT id FROM agent_catalog.categories WHERE name = %s", (category_name.strip(),))
        return int(cur.fetchone()["id"])


def _ensure_business_function(conn: Connection, business_function_name: str) -> int:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.business_functions (name)
            VALUES (%s)
            ON CONFLICT (name) DO NOTHING
            RETURNING id
            """,
            (business_function_name.strip(),),
        )
        row = cur.fetchone()
        if row:
            return int(row["id"])
        cur.execute(
            "SELECT id FROM agent_catalog.business_functions WHERE name = %s",
            (business_function_name.strip(),),
        )
        return int(cur.fetchone()["id"])


def _ensure_tag(conn: Connection, tag_name: str) -> int:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.tags (name)
            VALUES (%s)
            ON CONFLICT (name) DO NOTHING
            RETURNING id
            """,
            (tag_name.strip(),),
        )
        row = cur.fetchone()
        if row:
            return int(row["id"])
        cur.execute("SELECT id FROM agent_catalog.tags WHERE name = %s", (tag_name.strip(),))
        return int(cur.fetchone()["id"])


def _replace_tags(conn: Connection, agent_id: int, tags: list[str]) -> None:
    normalized_tags = [tag.strip() for tag in tags if tag.strip()]
    with conn.cursor() as cur:
        cur.execute("DELETE FROM agent_catalog.agent_tags WHERE agent_id = %s", (agent_id,))
    for tag in normalized_tags:
        tag_id = _ensure_tag(conn, tag)
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO agent_catalog.agent_tags (agent_id, tag_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
                """,
                (agent_id, tag_id),
            )


def _write_audit_event(
    conn: Connection,
    *,
    entity_type: str,
    entity_id: int,
    event_name: str,
    actor_user_id: int | None = None,
    payload: dict[str, Any] | None = None,
) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.audit_events (entity_type, entity_id, event_name, actor_user_id, event_payload)
            VALUES (%s, %s, %s, %s, %s::jsonb)
            """,
            (entity_type, entity_id, event_name, actor_user_id, Jsonb(payload or {})),
        )


def _record_analytics_event(
    conn: Connection,
    *,
    agent_id: int | None,
    event_name: str,
    payload: dict[str, Any] | None = None,
) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.analytics_events (agent_id, event_name, event_payload)
            VALUES (%s, %s, %s::jsonb)
            """,
            (agent_id, event_name, Jsonb(payload or {})),
        )


def _base_select() -> str:
    return """
        SELECT
            a.id,
            a.slug,
            a.name,
            a.summary,
            a.description,
            c.name AS category,
            bf.name AS business_function,
            owner.display_name AS owner_name,
            owner.email AS owner_email,
            teams.name AS owner_team,
            tech.display_name AS technical_owner_name,
            a.status,
            a.approval_status,
            a.metadata_source,
            a.environment,
            a.data_classification,
            a.supported_inputs,
            a.expected_outputs,
            a.model_provider,
            a.tool_dependencies,
            a.authentication_requirements,
            a.launch_url,
            a.documentation_url,
            a.repository_url,
            a.limitations,
            a.primary_action,
            a.last_reviewed_at,
            a.published_at,
            a.created_at,
            a.updated_at,
            COALESCE(ARRAY_AGG(DISTINCT tags.name) FILTER (WHERE tags.name IS NOT NULL), ARRAY[]::TEXT[]) AS tags
        FROM agent_catalog.agents a
        LEFT JOIN agent_catalog.categories c ON c.id = a.category_id
        LEFT JOIN agent_catalog.business_functions bf ON bf.id = a.business_function_id
        LEFT JOIN agent_catalog.users owner ON owner.id = a.owner_user_id
        LEFT JOIN agent_catalog.users tech ON tech.id = a.technical_owner_user_id
        LEFT JOIN agent_catalog.teams teams ON teams.id = a.owner_team_id
        LEFT JOIN agent_catalog.agent_tags at ON at.agent_id = a.id
        LEFT JOIN agent_catalog.tags tags ON tags.id = at.tag_id
    """


def _where_clause(query: AgentQuery) -> tuple[str, list[Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    if query.q:
        term = f"%{query.q.strip()}%"
        clauses.append(
            """
            (
                a.name ILIKE %s OR
                a.summary ILIKE %s OR
                COALESCE(a.description, '') ILIKE %s OR
                COALESCE(a.model_provider, '') ILIKE %s OR
                COALESCE(owner.display_name, '') ILIKE %s OR
                COALESCE(teams.name, '') ILIKE %s OR
                COALESCE(tags.name, '') ILIKE %s
            )
            """
        )
        params.extend([term] * 7)
    if query.category:
        clauses.append("c.name = %s")
        params.append(query.category)
    if query.business_function:
        clauses.append("bf.name = %s")
        params.append(query.business_function)
    if query.owner_team:
        clauses.append("teams.name = %s")
        params.append(query.owner_team)
    if query.status:
        clauses.append("a.status = %s")
        params.append(query.status)
    if query.approval_status:
        clauses.append("a.approval_status = %s")
        params.append(query.approval_status)
    if query.metadata_source:
        clauses.append("a.metadata_source = %s")
        params.append(query.metadata_source)
    if query.model_provider:
        clauses.append("a.model_provider = %s")
        params.append(query.model_provider)
    if query.data_classification:
        clauses.append("a.data_classification = %s")
        params.append(query.data_classification)
    if query.environment:
        clauses.append("a.environment = %s")
        params.append(query.environment)
    if query.tag:
        clauses.append("tags.name = %s")
        params.append(query.tag)

    if not clauses:
        return "", params
    return " WHERE " + " AND ".join(clauses), params


def _order_by(sort: str) -> str:
    if sort == "alphabetical":
        return " ORDER BY a.name ASC "
    if sort == "status":
        return " ORDER BY a.status ASC, a.updated_at DESC "
    if sort == "name":
        return " ORDER BY a.name ASC "
    return " ORDER BY a.updated_at DESC "


def list_agents(conn: Connection, query: AgentQuery) -> tuple[list[dict[str, Any]], int]:
    where_sql, params = _where_clause(query)
    group_by = """
        GROUP BY
            a.id, c.name, bf.name, owner.display_name, owner.email, teams.name, tech.display_name
    """
    select_sql = _base_select() + where_sql + group_by + _order_by(query.sort) + " LIMIT %s OFFSET %s"
    count_sql = (
        "SELECT COUNT(DISTINCT a.id) AS total FROM agent_catalog.agents a "
        "LEFT JOIN agent_catalog.categories c ON c.id = a.category_id "
        "LEFT JOIN agent_catalog.business_functions bf ON bf.id = a.business_function_id "
        "LEFT JOIN agent_catalog.users owner ON owner.id = a.owner_user_id "
        "LEFT JOIN agent_catalog.teams teams ON teams.id = a.owner_team_id "
        "LEFT JOIN agent_catalog.agent_tags at ON at.agent_id = a.id "
        "LEFT JOIN agent_catalog.tags tags ON tags.id = at.tag_id "
        + where_sql
    )

    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(select_sql, (*params, query.limit, query.offset))
        rows = list(cur.fetchall())
        cur.execute(count_sql, params)
        total = int(cur.fetchone()["total"])
    return rows, total


def get_agent(conn: Connection, agent_id: int) -> dict[str, Any] | None:
    sql = _base_select() + " WHERE a.id = %s GROUP BY a.id, c.name, bf.name, owner.display_name, owner.email, teams.name, tech.display_name"
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(sql, (agent_id,))
        return cur.fetchone()


def create_agent(conn: Connection, payload: AgentWrite) -> dict[str, Any]:
    owner_team_id = _ensure_team(conn, payload.owner_team)
    owner_user_id = _ensure_user(conn, payload.owner_name, payload.owner_email, owner_team_id)
    technical_owner_user_id = (
        _ensure_user(
            conn,
            payload.technical_owner_name,
            payload.technical_owner_email,
            owner_team_id,
        )
        if payload.technical_owner_name
        else None
    )
    category_id = _ensure_category(conn, payload.category)
    business_function_id = _ensure_business_function(conn, payload.business_function)

    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.agents (
                slug, name, summary, description, category_id, business_function_id, owner_user_id, owner_team_id,
                technical_owner_user_id, status, approval_status, metadata_source, environment,
                data_classification, supported_inputs, expected_outputs, model_provider,
                tool_dependencies, authentication_requirements, launch_url, documentation_url,
                repository_url, limitations, primary_action
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s
            )
            RETURNING id
            """,
            (
                payload.slug,
                payload.name,
                payload.summary,
                payload.description,
                category_id,
                business_function_id,
                owner_user_id,
                owner_team_id,
                technical_owner_user_id,
                payload.status,
                payload.approval_status,
                payload.metadata_source,
                payload.environment,
                payload.data_classification,
                payload.supported_inputs,
                payload.expected_outputs,
                payload.model_provider,
                payload.tool_dependencies,
                payload.authentication_requirements,
                str(payload.launch_url) if payload.launch_url else None,
                str(payload.documentation_url) if payload.documentation_url else None,
                str(payload.repository_url) if payload.repository_url else None,
                payload.limitations,
                payload.primary_action,
            ),
        )
        agent_id = int(cur.fetchone()["id"])

    _replace_tags(conn, agent_id, payload.tags)
    _write_audit_event(
        conn,
        entity_type="agent",
        entity_id=agent_id,
        event_name="agent_created",
        actor_user_id=owner_user_id,
        payload={"status": payload.status, "approval_status": payload.approval_status},
    )
    return get_agent(conn, agent_id)


def update_agent(conn: Connection, agent_id: int, payload: AgentWrite) -> dict[str, Any] | None:
    if not get_agent(conn, agent_id):
        return None

    owner_team_id = _ensure_team(conn, payload.owner_team)
    owner_user_id = _ensure_user(conn, payload.owner_name, payload.owner_email, owner_team_id)
    technical_owner_user_id = (
        _ensure_user(
            conn,
            payload.technical_owner_name,
            payload.technical_owner_email,
            owner_team_id,
        )
        if payload.technical_owner_name
        else None
    )
    category_id = _ensure_category(conn, payload.category)
    business_function_id = _ensure_business_function(conn, payload.business_function)

    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE agent_catalog.agents
            SET slug = %s,
                name = %s,
                summary = %s,
                description = %s,
                category_id = %s,
                business_function_id = %s,
                owner_user_id = %s,
                owner_team_id = %s,
                technical_owner_user_id = %s,
                status = %s,
                approval_status = %s,
                metadata_source = %s,
                environment = %s,
                data_classification = %s,
                supported_inputs = %s,
                expected_outputs = %s,
                model_provider = %s,
                tool_dependencies = %s,
                authentication_requirements = %s,
                launch_url = %s,
                documentation_url = %s,
                repository_url = %s,
                limitations = %s,
                primary_action = %s,
                updated_at = NOW()
            WHERE id = %s
            """,
            (
                payload.slug,
                payload.name,
                payload.summary,
                payload.description,
                category_id,
                business_function_id,
                owner_user_id,
                owner_team_id,
                technical_owner_user_id,
                payload.status,
                payload.approval_status,
                payload.metadata_source,
                payload.environment,
                payload.data_classification,
                payload.supported_inputs,
                payload.expected_outputs,
                payload.model_provider,
                payload.tool_dependencies,
                payload.authentication_requirements,
                str(payload.launch_url) if payload.launch_url else None,
                str(payload.documentation_url) if payload.documentation_url else None,
                str(payload.repository_url) if payload.repository_url else None,
                payload.limitations,
                payload.primary_action,
                agent_id,
            ),
        )

    _replace_tags(conn, agent_id, payload.tags)
    _write_audit_event(
        conn,
        entity_type="agent",
        entity_id=agent_id,
        event_name="agent_updated",
        actor_user_id=owner_user_id,
        payload={"status": payload.status, "approval_status": payload.approval_status},
    )
    return get_agent(conn, agent_id)


def update_agent_status(conn: Connection, agent_id: int, payload: AgentStatusUpdate) -> dict[str, Any] | None:
    if not get_agent(conn, agent_id):
        return None
    with conn.cursor() as cur:
        if payload.approval_status:
            cur.execute(
                """
                UPDATE agent_catalog.agents
                SET status = %s,
                    approval_status = %s,
                    updated_at = NOW(),
                    last_reviewed_at = NOW()
                WHERE id = %s
                """,
                (payload.status, payload.approval_status, agent_id),
            )
        else:
            cur.execute(
                """
                UPDATE agent_catalog.agents
                SET status = %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (payload.status, agent_id),
            )
    return get_agent(conn, agent_id)


def list_reviews(conn: Connection, agent_id: int) -> list[dict[str, Any]]:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT
                r.id,
                r.decision,
                r.comment,
                u.display_name AS reviewer_name,
                r.created_at
            FROM agent_catalog.reviews r
            LEFT JOIN agent_catalog.users u ON u.id = r.reviewer_user_id
            WHERE r.agent_id = %s
            ORDER BY r.created_at DESC
            """,
            (agent_id,),
        )
        return list(cur.fetchall())


def list_audit_events(conn: Connection, agent_id: int) -> list[dict[str, Any]]:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT
                ae.id,
                ae.entity_type,
                ae.entity_id,
                ae.event_name,
                u.display_name AS actor_name,
                ae.event_payload,
                ae.created_at
            FROM agent_catalog.audit_events ae
            LEFT JOIN agent_catalog.users u ON u.id = ae.actor_user_id
            WHERE ae.entity_type = 'agent' AND ae.entity_id = %s
            ORDER BY ae.created_at DESC
            """,
            (agent_id,),
        )
        return list(cur.fetchall())


def list_access_requests(conn: Connection, agent_id: int) -> list[dict[str, Any]]:
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT
                ar.id,
                ar.request_status,
                u.display_name AS requester_name,
                ar.requested_at,
                ar.resolved_at
            FROM agent_catalog.access_requests ar
            LEFT JOIN agent_catalog.users u ON u.id = ar.requester_user_id
            WHERE ar.agent_id = %s
            ORDER BY ar.requested_at DESC
            """,
            (agent_id,),
        )
        return list(cur.fetchall())


def create_access_request(
    conn: Connection,
    *,
    agent_id: int,
    requester_name: str,
    requester_email: str | None = None,
    requester_team: str = "Portal Users",
) -> int:
    team_id = _ensure_team(conn, requester_team)
    requester_user_id = _ensure_user(conn, requester_name, requester_email, team_id)
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO agent_catalog.access_requests (agent_id, requester_user_id, request_status)
            VALUES (%s, %s, 'submitted')
            RETURNING id
            """,
            (agent_id, requester_user_id),
        )
        request_id = int(cur.fetchone()["id"])

    _record_analytics_event(conn, agent_id=agent_id, event_name="request_access", payload={"request_id": request_id})
    _write_audit_event(
        conn,
        entity_type="agent",
        entity_id=agent_id,
        event_name="access_requested",
        actor_user_id=requester_user_id,
        payload={"request_id": request_id},
    )
    return request_id


def get_analytics_summary(conn: Connection, agent_id: int | None = None) -> dict[str, int]:
    where_sql = ""
    params: tuple[Any, ...] = ()
    if agent_id is not None:
        where_sql = "WHERE agent_id = %s"
        params = (agent_id,)
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            f"""
            SELECT
                COUNT(*) FILTER (WHERE event_name = 'agent_view') AS views,
                COUNT(*) FILTER (WHERE event_name = 'launch') AS launches,
                COUNT(*) FILTER (WHERE event_name = 'catalog_search') AS searches,
                COUNT(*) FILTER (WHERE event_name = 'request_access') AS access_requests,
                COUNT(*) FILTER (WHERE event_name = 'contact_owner') AS contact_owner,
                COUNT(*) FILTER (WHERE event_name = 'view_demo') AS view_demo
            FROM agent_catalog.analytics_events
            {where_sql}
            """,
            params,
        )
        row = cur.fetchone() or {}
    return {name: int(row.get(name) or 0) for name in ("views", "launches", "searches", "access_requests", "contact_owner", "view_demo")}


def record_catalog_search(conn: Connection, query: AgentQuery) -> None:
    _record_analytics_event(
        conn,
        agent_id=None,
        event_name="catalog_search",
        payload={
            "q": query.q,
            "category": query.category,
            "business_function": query.business_function,
            "owner_team": query.owner_team,
            "status": query.status,
            "approval_status": query.approval_status,
            "model_provider": query.model_provider,
            "data_classification": query.data_classification,
            "environment": query.environment,
            "tag": query.tag,
            "sort": query.sort,
        },
    )


def record_agent_view(conn: Connection, agent_id: int) -> None:
    _record_analytics_event(conn, agent_id=agent_id, event_name="agent_view", payload={})


def record_agent_action(conn: Connection, agent_id: int, event_name: str, payload: dict[str, Any] | None = None) -> None:
    _record_analytics_event(conn, agent_id=agent_id, event_name=event_name, payload=payload)


def transition_agent_lifecycle(
    conn: Connection,
    *,
    agent_id: int,
    action: str,
    comment: str | None,
    reviewer_name: str,
    reviewer_email: str | None,
) -> dict[str, Any] | None:
    agent = get_agent(conn, agent_id)
    if not agent:
        return None

    reviewer_user_id = _ensure_role_user(conn, reviewer_name, reviewer_email, "Catalog Admin", "admin")
    normalized_comment = (comment or "").strip() or None

    status = agent["status"]
    approval_status = agent["approval_status"]
    event_name = ""
    decision: str | None = None
    published_at_sql = "published_at"
    published_at_value = agent.get("published_at")

    if action == "submit":
        status = "review"
        approval_status = "pending_review"
        event_name = "agent_submitted_for_review"
    elif action == "approve":
        status = "approved"
        approval_status = "approved"
        event_name = "agent_approved"
        decision = "approved"
    elif action == "reject":
        status = "draft"
        approval_status = "rejected"
        event_name = "agent_rejected"
        decision = "rejected"
    elif action == "publish":
        status = "production"
        approval_status = "approved"
        event_name = "agent_published"
        published_at_value = "NOW()"
    elif action == "archive":
        status = "deprecated"
        event_name = "agent_archived"
    elif action == "retire":
        status = "retired"
        event_name = "agent_retired"
    else:
        raise ValueError(f"Unsupported lifecycle action: {action}")

    with conn.cursor() as cur:
        if published_at_value == "NOW()":
            cur.execute(
                f"""
                UPDATE agent_catalog.agents
                SET status = %s,
                    approval_status = %s,
                    updated_at = NOW(),
                    last_reviewed_at = NOW(),
                    {published_at_sql} = NOW()
                WHERE id = %s
                """,
                (status, approval_status, agent_id),
            )
        else:
            cur.execute(
                """
                UPDATE agent_catalog.agents
                SET status = %s,
                    approval_status = %s,
                    updated_at = NOW(),
                    last_reviewed_at = NOW()
                WHERE id = %s
                """,
                (status, approval_status, agent_id),
            )

    if decision:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO agent_catalog.reviews (agent_id, reviewer_user_id, decision, comment)
                VALUES (%s, %s, %s, %s)
                """,
                (agent_id, reviewer_user_id, decision, normalized_comment),
            )

    _write_audit_event(
        conn,
        entity_type="agent",
        entity_id=agent_id,
        event_name=event_name,
        actor_user_id=reviewer_user_id,
        payload={"action": action, "comment": normalized_comment, "status": status, "approval_status": approval_status},
    )
    return get_agent(conn, agent_id)
