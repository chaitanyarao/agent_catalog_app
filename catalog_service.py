from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from psycopg.rows import dict_row

from catalog_models import (
    AccessRequestRecord,
    ActionResult,
    AgentDetail,
    AgentListResponse,
    AgentQuery,
    AgentStatusUpdate,
    AgentSummary,
    AgentWrite,
    AnalyticsSummary,
    AuditEventRecord,
    ReviewRecord,
    ReviewSubmission,
)
from catalog_repository import (
    create_access_request,
    create_agent,
    get_agent,
    get_analytics_summary,
    list_access_requests,
    list_agents,
    list_audit_events,
    list_reviews,
    record_agent_action,
    record_agent_view,
    record_catalog_search,
    transition_agent_lifecycle,
    update_agent,
    update_agent_status,
)
from db import DatabaseConnectionError, get_connection, initialize_schema


class AgentNotFoundError(RuntimeError):
    pass


class AgentValidationError(RuntimeError):
    pass


ALLOWED_CATEGORIES = {
    "Operations",
    "Engineering",
    "Analytics",
    "Knowledge Management",
    "Customer Support",
}

ALLOWED_BUSINESS_FUNCTIONS = {
    "Manufacturing",
    "Supply Chain",
    "Aftermarket",
    "Finance",
    "IT",
    "Data and Analytics",
}

ALLOWED_MODEL_PROVIDERS = {
    "Azure OpenAI",
    "OpenAI",
    "Databricks",
    "Anthropic",
    "Custom",
}


@contextmanager
def _connection() -> Iterator:
    with get_connection() as conn:
        conn.row_factory = dict_row
        yield conn
        conn.commit()


def startup_database() -> None:
    try:
        initialize_schema()
    except DatabaseConnectionError:
        # Keep the app bootable when DB secrets are not available yet.
        return


def _validate_payload(payload: AgentWrite) -> None:
    if payload.environment != "dev":
        raise AgentValidationError("The MVP only supports internal agent listings in the dev environment.")
    if payload.metadata_source not in {"manual", "synced", "hybrid"}:
        raise AgentValidationError("Unsupported metadata source.")
    if payload.category not in ALLOWED_CATEGORIES:
        raise AgentValidationError("Category must be one of the approved internal taxonomy values.")
    if payload.business_function not in ALLOWED_BUSINESS_FUNCTIONS:
        raise AgentValidationError("Business function must be one of the approved internal taxonomy values.")
    if payload.model_provider and payload.model_provider not in ALLOWED_MODEL_PROVIDERS:
        raise AgentValidationError("Model provider must be one of the approved taxonomy values.")


def list_catalog_agents(query: AgentQuery, *, track_analytics: bool = True) -> AgentListResponse:
    with _connection() as conn:
        rows, total = list_agents(conn, query)
        if track_analytics:
            record_catalog_search(conn, query)
    items = [AgentSummary.model_validate(row) for row in rows]
    return AgentListResponse(items=items, total=total, limit=query.limit, offset=query.offset)


def get_catalog_agent(agent_id: int) -> AgentDetail:
    with _connection() as conn:
        row = get_agent(conn, agent_id)
        if row:
            record_agent_view(conn, agent_id)
    if not row:
        raise AgentNotFoundError(f"Agent {agent_id} was not found.")
    return AgentDetail.model_validate(row)


def create_catalog_agent(payload: AgentWrite) -> AgentDetail:
    _validate_payload(payload)
    with _connection() as conn:
        row = create_agent(conn, payload)
    return AgentDetail.model_validate(row)


def update_catalog_agent(agent_id: int, payload: AgentWrite) -> AgentDetail:
    _validate_payload(payload)
    with _connection() as conn:
        row = update_agent(conn, agent_id, payload)
    if not row:
        raise AgentNotFoundError(f"Agent {agent_id} was not found.")
    return AgentDetail.model_validate(row)


def change_catalog_agent_status(agent_id: int, payload: AgentStatusUpdate) -> AgentDetail:
    with _connection() as conn:
        row = update_agent_status(conn, agent_id, payload)
    if not row:
        raise AgentNotFoundError(f"Agent {agent_id} was not found.")
    return AgentDetail.model_validate(row)


def get_catalog_reviews(agent_id: int) -> list[ReviewRecord]:
    with _connection() as conn:
        if not get_agent(conn, agent_id):
            raise AgentNotFoundError(f"Agent {agent_id} was not found.")
        rows = list_reviews(conn, agent_id)
    return [ReviewRecord.model_validate(row) for row in rows]


def review_catalog_agent(agent_id: int, payload: ReviewSubmission) -> AgentDetail:
    with _connection() as conn:
        existing = get_agent(conn, agent_id)
        if not existing:
            raise AgentNotFoundError(f"Agent {agent_id} was not found.")

        current_status = existing["status"]
        current_approval = existing["approval_status"]

        if payload.action == "submit" and current_status != "draft":
            raise AgentValidationError("Only draft listings can be submitted for review.")
        if payload.action in {"approve", "reject"} and current_status != "review":
            raise AgentValidationError("Only listings in review can be approved or rejected.")
        if payload.action == "publish" and current_approval != "approved":
            raise AgentValidationError("Only approved listings can be published.")
        if payload.action == "archive" and current_status != "production":
            raise AgentValidationError("Only published listings can be archived.")
        if payload.action == "retire" and current_status not in {"production", "deprecated"}:
            raise AgentValidationError("Only published or archived listings can be retired.")

        row = transition_agent_lifecycle(
            conn,
            agent_id=agent_id,
            action=payload.action,
            comment=payload.comment,
            reviewer_name=payload.reviewer_name,
            reviewer_email=payload.reviewer_email,
        )

    if not row:
        raise AgentNotFoundError(f"Agent {agent_id} was not found.")
    return AgentDetail.model_validate(row)


def get_catalog_analytics(agent_id: int | None = None) -> AnalyticsSummary:
    with _connection() as conn:
        summary = get_analytics_summary(conn, agent_id)
    return AnalyticsSummary.model_validate(summary)


def get_catalog_audit_events(agent_id: int) -> list[AuditEventRecord]:
    with _connection() as conn:
        if not get_agent(conn, agent_id):
            raise AgentNotFoundError(f"Agent {agent_id} was not found.")
        rows = list_audit_events(conn, agent_id)
    return [AuditEventRecord.model_validate(row) for row in rows]


def get_catalog_access_requests(agent_id: int) -> list[AccessRequestRecord]:
    with _connection() as conn:
        if not get_agent(conn, agent_id):
            raise AgentNotFoundError(f"Agent {agent_id} was not found.")
        rows = list_access_requests(conn, agent_id)
    return [AccessRequestRecord.model_validate(row) for row in rows]


def perform_agent_primary_action(agent_id: int) -> ActionResult:
    with _connection() as conn:
        row = get_agent(conn, agent_id)
        if not row:
            raise AgentNotFoundError(f"Agent {agent_id} was not found.")

        action = row["primary_action"]
        owner_name = row.get("owner_name") or "Agent owner"
        owner_email = row.get("owner_email")

        if action == "Launch":
            if not row.get("launch_url"):
                return ActionResult(
                    action=action,
                    success=False,
                    message="Launch is not available yet because this listing does not have a launch URL configured.",
                )
            record_agent_action(conn, agent_id, "launch", {"target": row["launch_url"]})
            return ActionResult(action=action, success=True, message="Launching agent.", redirect_url=str(row["launch_url"]))

        if action == "View Demo":
            redirect_target = row.get("launch_url") or row.get("documentation_url")
            if not redirect_target:
                return ActionResult(
                    action=action,
                    success=False,
                    message="A demo link has not been configured yet for this listing.",
                )
            record_agent_action(conn, agent_id, "view_demo", {"target": redirect_target})
            return ActionResult(action=action, success=True, message="Opening the agent demo.", redirect_url=str(redirect_target))

        if action == "Request Access":
            request_id = create_access_request(
                conn,
                agent_id=agent_id,
                requester_name="Portal User",
                requester_email=None,
            )
            return ActionResult(
                action=action,
                success=True,
                message="Access request submitted. Follow the owner guidance below while the request is processed.",
                access_request_id=request_id,
                contact_email=owner_email,
            )

        if action == "Contact Owner":
            record_agent_action(conn, agent_id, "contact_owner", {"owner_email": owner_email})
            return ActionResult(
                action=action,
                success=bool(owner_email),
                message=f"Contact {owner_name} to request access or onboarding details."
                if owner_email
                else f"Contact {owner_name}; no owner email is configured yet.",
                contact_email=owner_email,
            )

    return ActionResult(action="Launch", success=False, message="Unsupported primary action.")
