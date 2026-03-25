from __future__ import annotations

from pathlib import Path
import re

from fastapi import FastAPI, Form, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from catalog_models import AgentListResponse, AgentQuery, AgentStatusUpdate, AgentWrite, ReviewSubmission
from catalog_service import (
    AgentNotFoundError,
    AgentValidationError,
    change_catalog_agent_status,
    create_catalog_agent,
    get_catalog_access_requests,
    get_catalog_agent,
    get_catalog_analytics,
    get_catalog_audit_events,
    get_catalog_reviews,
    list_catalog_agents,
    perform_agent_primary_action,
    review_catalog_agent,
    startup_database,
    update_catalog_agent,
)
from db import DatabaseConnectionError, database_config_snapshot
from taxonomy import get_taxonomy_snapshot
from ui_pages import (
    render_action_result_page,
    render_analytics_page,
    render_agent_detail_page,
    render_admin_page,
    render_agent_form_page,
    render_catalog_page,
    render_home_page,
    render_my_agents_page,
    render_placeholder_page,
    render_review_page,
)


app = FastAPI(title="AI Apps Catalog Portal", version="0.1.0")
app.mount("/static", StaticFiles(directory=Path(__file__).with_name("static")), name="static")


def _slugify(value: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "-", value.strip().lower())
    return normalized.strip("-") or "agent"


def _agent_write_from_form(
    *,
    name: str,
    summary: str,
    description: str = "",
    category: str,
    business_function: str,
    tags: str = "",
    owner_name: str,
    owner_email: str = "",
    owner_team: str,
    technical_owner_name: str = "",
    technical_owner_email: str = "",
    status: str = "draft",
    approval_status: str = "not_submitted",
    metadata_source: str = "manual",
    environment: str = "dev",
    data_classification: str = "",
    supported_inputs: str = "",
    expected_outputs: str = "",
    model_provider: str = "",
    tool_dependencies: str = "",
    authentication_requirements: str = "",
    launch_url: str = "",
    documentation_url: str = "",
    repository_url: str = "",
    limitations: str = "",
    primary_action: str = "Launch",
) -> AgentWrite:
    return AgentWrite(
        slug=_slugify(name),
        name=name,
        summary=summary,
        description=description or None,
        category=category,
        business_function=business_function,
        tags=[part.strip() for part in tags.split(",") if part.strip()],
        owner_name=owner_name,
        owner_email=owner_email or None,
        owner_team=owner_team,
        technical_owner_name=technical_owner_name or None,
        technical_owner_email=technical_owner_email or None,
        status=status,
        approval_status=approval_status,
        metadata_source=metadata_source,
        environment=environment,
        data_classification=data_classification or None,
        supported_inputs=supported_inputs or None,
        expected_outputs=expected_outputs or None,
        model_provider=model_provider or None,
        tool_dependencies=tool_dependencies or None,
        authentication_requirements=authentication_requirements or None,
        launch_url=launch_url or None,
        documentation_url=documentation_url or None,
        repository_url=repository_url or None,
        limitations=limitations or None,
        primary_action=primary_action,
    )


@app.on_event("startup")
def on_startup() -> None:
    startup_database()


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    config = database_config_snapshot()
    featured_agents: list[dict] = []
    categories: list[dict] = []
    try:
        featured_agents = [item.model_dump() for item in list_catalog_agents(AgentQuery(limit=3), track_analytics=False).items]
        categories = get_taxonomy_snapshot()["categories"]
    except DatabaseConnectionError:
        pass
    return render_home_page(config=config, featured_agents=featured_agents, categories=categories)


@app.get("/catalog", response_class=HTMLResponse)
def catalog_page(
    q: str | None = None,
    category: str | None = None,
    business_function: str | None = None,
    environment: str | None = None,
    status: str | None = None,
    metadata_source: str | None = None,
    sort: str = Query(default="recently_updated"),
) -> str:
    try:
        taxonomy = get_taxonomy_snapshot()
        result = list_catalog_agents(
            AgentQuery(
                q=q,
                category=category,
                business_function=business_function,
                environment=environment,
                status=status,
                metadata_source=metadata_source,
                sort=sort,
                limit=20,
            )
        )
        items = [item.model_dump() for item in result.items]
        return render_catalog_page(
            filters={
                "q": q,
                "category": category,
                "business_function": business_function,
                "environment": environment,
                "status": status,
                "metadata_source": metadata_source,
                "sort": sort,
            },
            agents=items,
            total=result.total,
            taxonomy=taxonomy,
        )
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/agents/{agent_id}", response_class=HTMLResponse)
def agent_detail_page(agent_id: int) -> str:
    try:
        agent = get_catalog_agent(agent_id).model_dump()
        reviews = [item.model_dump() for item in get_catalog_reviews(agent_id)]
        analytics = get_catalog_analytics(agent_id).model_dump()
        audit_events = [item.model_dump() for item in get_catalog_audit_events(agent_id)]
        access_requests = [item.model_dump() for item in get_catalog_access_requests(agent_id)]
        return render_agent_detail_page(
            agent=agent,
            reviews=reviews,
            analytics=analytics,
            audit_events=audit_events,
            access_requests=access_requests,
        )
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/agents/{agent_id}/action", response_class=HTMLResponse)
def agent_primary_action_page(agent_id: int):
    try:
        agent = get_catalog_agent(agent_id).model_dump()
        result = perform_agent_primary_action(agent_id).model_dump()
        if result.get("redirect_url"):
            return RedirectResponse(url=result["redirect_url"], status_code=303)
        access_requests = [item.model_dump() for item in get_catalog_access_requests(agent_id)]
        return render_action_result_page(agent=agent, result=result, access_requests=access_requests)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/submit-agent", response_class=HTMLResponse)
def submit_agent_page() -> str:
    try:
        taxonomy = get_taxonomy_snapshot()
        return render_agent_form_page(
            title="Submit AI App",
            submit_label="Save Draft AI App",
            taxonomy=taxonomy,
            values={"environment": "dev", "metadata_source": "manual", "status": "draft", "approval_status": "not_submitted"},
        )
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/submit-agent")
def submit_agent_form(
    name: str = Form(...),
    summary: str = Form(...),
    description: str = Form(""),
    category: str = Form(...),
    business_function: str = Form(...),
    tags: str = Form(""),
    owner_name: str = Form(...),
    owner_email: str = Form(""),
    owner_team: str = Form(...),
    technical_owner_name: str = Form(""),
    technical_owner_email: str = Form(""),
    status: str = Form("draft"),
    approval_status: str = Form("not_submitted"),
    metadata_source: str = Form("manual"),
    environment: str = Form("dev"),
    data_classification: str = Form(""),
    supported_inputs: str = Form(""),
    expected_outputs: str = Form(""),
    model_provider: str = Form(""),
    tool_dependencies: str = Form(""),
    authentication_requirements: str = Form(""),
    launch_url: str = Form(""),
    documentation_url: str = Form(""),
    repository_url: str = Form(""),
    limitations: str = Form(""),
    primary_action: str = Form("Launch"),
):
    try:
        payload = _agent_write_from_form(
            name=name,
            summary=summary,
            description=description,
            category=category,
            business_function=business_function,
            tags=tags,
            owner_name=owner_name,
            owner_email=owner_email,
            owner_team=owner_team,
            technical_owner_name=technical_owner_name,
            technical_owner_email=technical_owner_email,
            status=status,
            approval_status=approval_status,
            metadata_source=metadata_source,
            environment=environment,
            data_classification=data_classification,
            supported_inputs=supported_inputs,
            expected_outputs=expected_outputs,
            model_provider=model_provider,
            tool_dependencies=tool_dependencies,
            authentication_requirements=authentication_requirements,
            launch_url=launch_url,
            documentation_url=documentation_url,
            repository_url=repository_url,
            limitations=limitations,
            primary_action=primary_action,
        )
        created = create_catalog_agent(payload)
        return RedirectResponse(url=f"/my-agents?saved={created.id}", status_code=303)
    except AgentValidationError as exc:
        taxonomy = get_taxonomy_snapshot()
        return HTMLResponse(
            render_agent_form_page(
                title="Submit AI App",
                submit_label="Save Draft AI App",
                taxonomy=taxonomy,
                values=locals(),
                error=str(exc),
            ),
            status_code=400,
        )
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/agents/{agent_id}/edit", response_class=HTMLResponse)
def edit_agent_page(agent_id: int) -> str:
    try:
        agent = get_catalog_agent(agent_id).model_dump()
        taxonomy = get_taxonomy_snapshot()
        return render_agent_form_page(
            title=f"Edit AI App: {agent['name']}",
            submit_label="Save Draft Changes",
            taxonomy=taxonomy,
            values=agent,
            form_action=f"/agents/{agent_id}/edit",
        )
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/agents/{agent_id}/edit")
def edit_agent_form(
    agent_id: int,
    name: str = Form(...),
    summary: str = Form(...),
    description: str = Form(""),
    category: str = Form(...),
    business_function: str = Form(...),
    tags: str = Form(""),
    owner_name: str = Form(...),
    owner_email: str = Form(""),
    owner_team: str = Form(...),
    technical_owner_name: str = Form(""),
    technical_owner_email: str = Form(""),
    status: str = Form("draft"),
    approval_status: str = Form("not_submitted"),
    metadata_source: str = Form("manual"),
    environment: str = Form("dev"),
    data_classification: str = Form(""),
    supported_inputs: str = Form(""),
    expected_outputs: str = Form(""),
    model_provider: str = Form(""),
    tool_dependencies: str = Form(""),
    authentication_requirements: str = Form(""),
    launch_url: str = Form(""),
    documentation_url: str = Form(""),
    repository_url: str = Form(""),
    limitations: str = Form(""),
    primary_action: str = Form("Launch"),
):
    try:
        payload = _agent_write_from_form(
            name=name,
            summary=summary,
            description=description,
            category=category,
            business_function=business_function,
            tags=tags,
            owner_name=owner_name,
            owner_email=owner_email,
            owner_team=owner_team,
            technical_owner_name=technical_owner_name,
            technical_owner_email=technical_owner_email,
            status=status,
            approval_status=approval_status,
            metadata_source=metadata_source,
            environment=environment,
            data_classification=data_classification,
            supported_inputs=supported_inputs,
            expected_outputs=expected_outputs,
            model_provider=model_provider,
            tool_dependencies=tool_dependencies,
            authentication_requirements=authentication_requirements,
            launch_url=launch_url,
            documentation_url=documentation_url,
            repository_url=repository_url,
            limitations=limitations,
            primary_action=primary_action,
        )
        updated = update_catalog_agent(agent_id, payload)
        return RedirectResponse(url=f"/my-agents?updated={updated.id}", status_code=303)
    except AgentValidationError as exc:
        taxonomy = get_taxonomy_snapshot()
        return HTMLResponse(
            render_agent_form_page(
                title=f"Edit AI App: {name}",
                submit_label="Save Draft Changes",
                taxonomy=taxonomy,
                values=locals(),
                error=str(exc),
                form_action=f"/agents/{agent_id}/edit",
            ),
            status_code=400,
        )
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/my-agents", response_class=HTMLResponse)
def my_agents_page(saved: int | None = None, updated: int | None = None) -> str:
    banner = None
    if saved is not None:
        banner = f"Draft AI app #{saved} was saved successfully. You can reopen it anytime from this page."
    elif updated is not None:
        banner = f"Draft AI app #{updated} was updated successfully."

    try:
        drafts_result = list_catalog_agents(AgentQuery(status="draft", sort="recently_updated", limit=20), track_analytics=False)
        recent_result = list_catalog_agents(AgentQuery(sort="recently_updated", limit=10), track_analytics=False)
        return render_my_agents_page(
            drafts=[item.model_dump() for item in drafts_result.items],
            recently_updated=[item.model_dump() for item in recent_result.items],
            banner=banner,
        )
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/analytics", response_class=HTMLResponse)
def analytics_page() -> str:
    try:
        analytics = get_catalog_analytics().model_dump()
        top_agents = list_catalog_agents(AgentQuery(sort="recently_updated", limit=10), track_analytics=False)
        return render_analytics_page(
            analytics=analytics,
            top_agents=[item.model_dump() for item in top_agents.items],
        )
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/admin", response_class=HTMLResponse)
def admin_page(action: str | None = None, agent_id: int | None = None) -> str:
    banner = f"Action '{action}' completed for agent #{agent_id}." if action and agent_id else None
    try:
        review_queue = list_catalog_agents(AgentQuery(status="review", approval_status="pending_review", sort="recently_updated", limit=20), track_analytics=False)
        published_agents = list_catalog_agents(AgentQuery(status="production", sort="recently_updated", limit=20), track_analytics=False)
        archived_agents = list_catalog_agents(AgentQuery(status="deprecated", sort="recently_updated", limit=20), track_analytics=False)
        analytics = get_catalog_analytics().model_dump()
        config = database_config_snapshot()
        return render_admin_page(
            review_queue=[item.model_dump() for item in review_queue.items],
            published_agents=[item.model_dump() for item in published_agents.items],
            archived_agents=[item.model_dump() for item in archived_agents.items],
            analytics=analytics,
            config=config,
            banner=banner,
        )
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/agents/{agent_id}/review", response_class=HTMLResponse)
def review_agent_page(agent_id: int, success: str | None = None) -> str:
    try:
        agent = get_catalog_agent(agent_id).model_dump()
        reviews = [item.model_dump() for item in get_catalog_reviews(agent_id)]
        return render_review_page(agent=agent, reviews=reviews, success=success)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/agents/{agent_id}/review")
def review_agent_form(
    agent_id: int,
    action: str = Form(...),
    reviewer_name: str = Form("Portal Reviewer"),
    reviewer_email: str = Form(""),
    comment: str = Form(""),
):
    try:
        review_catalog_agent(
            agent_id,
            ReviewSubmission(
                action=action,
                reviewer_name=reviewer_name,
                reviewer_email=reviewer_email or None,
                comment=comment or None,
            ),
        )
        return RedirectResponse(url=f"/admin?action={action}&agent_id={agent_id}", status_code=303)
    except AgentValidationError as exc:
        agent = get_catalog_agent(agent_id).model_dump()
        reviews = [item.model_dump() for item in get_catalog_reviews(agent_id)]
        return HTMLResponse(render_review_page(agent=agent, reviews=reviews, error=str(exc)), status_code=400)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/health")
def health() -> dict:
    config = database_config_snapshot()
    return {"status": "ok", "database": config}


@app.get("/api/taxonomy")
def taxonomy_endpoint():
    try:
        return get_taxonomy_snapshot()
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/agents", response_model=AgentListResponse)
def list_agents_endpoint(
    q: str | None = None,
    category: str | None = None,
    business_function: str | None = None,
    owner_team: str | None = None,
    status: str | None = None,
    approval_status: str | None = None,
    metadata_source: str | None = None,
    model_provider: str | None = None,
    data_classification: str | None = None,
    environment: str | None = None,
    tag: str | None = None,
    sort: str = Query(default="recently_updated"),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    query = AgentQuery(
        q=q,
        category=category,
        business_function=business_function,
        owner_team=owner_team,
        status=status,
        approval_status=approval_status,
        metadata_source=metadata_source,
        model_provider=model_provider,
        data_classification=data_classification,
        environment=environment,
        tag=tag,
        sort=sort,
        limit=limit,
        offset=offset,
    )
    try:
        return list_catalog_agents(query)
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/agents/{agent_id}")
def get_agent_endpoint(agent_id: int):
    try:
        return get_catalog_agent(agent_id)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/agents", status_code=201)
def create_agent_endpoint(payload: AgentWrite):
    try:
        return create_catalog_agent(payload)
    except AgentValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.put("/api/agents/{agent_id}")
def update_agent_endpoint(agent_id: int, payload: AgentWrite):
    try:
        return update_catalog_agent(agent_id, payload)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AgentValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.patch("/api/agents/{agent_id}/status")
def update_agent_status_endpoint(agent_id: int, payload: AgentStatusUpdate):
    try:
        return change_catalog_agent_status(agent_id, payload)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/agents/{agent_id}/reviews")
def list_agent_reviews_endpoint(agent_id: int):
    try:
        return get_catalog_reviews(agent_id)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/agents/{agent_id}/audit")
def list_agent_audit_endpoint(agent_id: int):
    try:
        return get_catalog_audit_events(agent_id)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/agents/{agent_id}/access-requests")
def list_agent_access_requests_endpoint(agent_id: int):
    try:
        return get_catalog_access_requests(agent_id)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/analytics")
def analytics_endpoint(agent_id: int | None = None):
    try:
        return get_catalog_analytics(agent_id)
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/agents/{agent_id}/action")
def agent_action_endpoint(agent_id: int):
    try:
        return perform_agent_primary_action(agent_id)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/agents/{agent_id}/review")
def review_agent_endpoint(agent_id: int, payload: ReviewSubmission):
    try:
        return review_catalog_agent(agent_id, payload)
    except AgentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except AgentValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/dev/seed-testing-agent")
def seed_testing_agent():
    payload = AgentWrite(
        slug="testing-agent",
        name="Testing Agent",
        summary="Synthetic internal agent used to validate catalog browsing, detail pages, and workflow behavior.",
        description=(
            "Testing Agent is a dummy internal enterprise agent created for UI and API validation. "
            "It simulates a production-style catalog record with complete metadata so the portal can "
            "be tested end to end without relying on a real business workflow."
        ),
        category="Operations",
        business_function="IT",
        tags=["internal-only", "dev", "manual-metadata", "testing"],
        owner_name="Taylor Owner",
        owner_email="taylor.owner@internal.local",
        owner_team="Platform Engineering",
        technical_owner_name="Jordan Builder",
        technical_owner_email="jordan.builder@internal.local",
        status="draft",
        approval_status="not_submitted",
        metadata_source="manual",
        environment="dev",
        data_classification="Internal",
        supported_inputs="Agent metadata payloads, search keywords, and sample workflow prompts.",
        expected_outputs="Catalog-ready metadata views, synthetic status examples, and testable navigation flows.",
        model_provider="Databricks",
        tool_dependencies="FastAPI, Lakebase PostgreSQL, Databricks Apps runtime",
        authentication_requirements="No authentication in MVP; intended for internal validation only.",
        launch_url="https://example.internal/testing-agent",
        documentation_url="https://example.internal/testing-agent/docs",
        repository_url="https://example.internal/testing-agent/repo",
        limitations="Synthetic record only. Not connected to a real agent runtime or production workflow.",
        primary_action="View Demo",
    )
    try:
        return create_catalog_agent(payload)
    except AgentValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except DatabaseConnectionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/dev/seed-testing-agent")
def seed_testing_agent_get():
    return seed_testing_agent()
