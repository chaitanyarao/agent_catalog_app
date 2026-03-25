from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


AgentStatus = Literal["draft", "review", "approved", "production", "deprecated", "retired"]
ApprovalStatus = Literal["not_submitted", "pending_review", "approved", "rejected"]
MetadataSource = Literal["manual", "synced", "hybrid"]
Environment = Literal["dev", "test", "prod"]
PrimaryAction = Literal["Launch", "Request Access", "Contact Owner", "View Demo"]
SortOption = Literal["recently_updated", "alphabetical", "status", "name"]
ReviewDecision = Literal["approved", "rejected"]
LifecycleAction = Literal["submit", "approve", "reject", "publish", "archive", "retire"]
AnalyticsEventName = Literal["catalog_search", "agent_view", "launch", "request_access", "contact_owner", "view_demo"]


class AgentWrite(BaseModel):
    slug: str = Field(min_length=3, max_length=120)
    name: str = Field(min_length=3, max_length=200)
    summary: str = Field(min_length=10, max_length=500)
    description: str | None = None
    category: str = Field(min_length=2, max_length=120)
    business_function: str = Field(min_length=2, max_length=120)
    tags: list[str] = Field(default_factory=list)
    owner_name: str = Field(min_length=2, max_length=200)
    owner_email: str | None = None
    owner_team: str = Field(min_length=2, max_length=200)
    technical_owner_name: str | None = None
    technical_owner_email: str | None = None
    status: AgentStatus = "draft"
    approval_status: ApprovalStatus = "not_submitted"
    metadata_source: MetadataSource = "manual"
    environment: Environment = "dev"
    data_classification: str | None = None
    supported_inputs: str | None = None
    expected_outputs: str | None = None
    model_provider: str | None = None
    tool_dependencies: str | None = None
    authentication_requirements: str | None = None
    launch_url: HttpUrl | None = None
    documentation_url: HttpUrl | None = None
    repository_url: HttpUrl | None = None
    limitations: str | None = None
    primary_action: PrimaryAction = "Launch"


class AgentStatusUpdate(BaseModel):
    status: AgentStatus
    approval_status: ApprovalStatus | None = None


class ReviewSubmission(BaseModel):
    action: LifecycleAction
    comment: str | None = None
    reviewer_name: str = Field(default="Portal Reviewer", min_length=2, max_length=200)
    reviewer_email: str | None = None


class AgentQuery(BaseModel):
    q: str | None = None
    category: str | None = None
    business_function: str | None = None
    owner_team: str | None = None
    status: AgentStatus | None = None
    approval_status: ApprovalStatus | None = None
    metadata_source: MetadataSource | None = None
    model_provider: str | None = None
    data_classification: str | None = None
    environment: Environment | None = None
    tag: str | None = None
    sort: SortOption = "recently_updated"
    limit: int = Field(default=25, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class AgentSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    summary: str
    category: str | None = None
    business_function: str | None = None
    owner_name: str | None = None
    owner_team: str | None = None
    status: AgentStatus
    approval_status: ApprovalStatus
    metadata_source: MetadataSource
    environment: Environment
    model_provider: str | None = None
    tags: list[str] = Field(default_factory=list)
    updated_at: datetime


class AgentDetail(AgentSummary):
    description: str | None = None
    technical_owner_name: str | None = None
    data_classification: str | None = None
    supported_inputs: str | None = None
    expected_outputs: str | None = None
    tool_dependencies: str | None = None
    authentication_requirements: str | None = None
    launch_url: str | None = None
    documentation_url: str | None = None
    repository_url: str | None = None
    limitations: str | None = None
    primary_action: PrimaryAction
    last_reviewed_at: datetime | None = None
    published_at: datetime | None = None
    created_at: datetime


class AgentListResponse(BaseModel):
    items: list[AgentSummary]
    total: int
    limit: int
    offset: int


class ReviewRecord(BaseModel):
    id: int
    decision: ReviewDecision
    comment: str | None = None
    reviewer_name: str | None = None
    created_at: datetime


class AccessRequestRecord(BaseModel):
    id: int
    request_status: str
    requester_name: str | None = None
    requested_at: datetime
    resolved_at: datetime | None = None


class AuditEventRecord(BaseModel):
    id: int
    entity_type: str
    entity_id: int
    event_name: str
    actor_name: str | None = None
    event_payload: dict = Field(default_factory=dict)
    created_at: datetime


class AnalyticsSummary(BaseModel):
    views: int = 0
    launches: int = 0
    searches: int = 0
    access_requests: int = 0
    contact_owner: int = 0
    view_demo: int = 0


class ActionResult(BaseModel):
    action: PrimaryAction
    success: bool
    message: str
    redirect_url: str | None = None
    access_request_id: int | None = None
    contact_email: str | None = None
