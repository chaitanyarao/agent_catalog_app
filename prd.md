# Product Requirements Document

## Product Name
Agent Catalog Portal

## Document Status
Draft v1

## Purpose
The Agent Catalog Portal is a web application that allows users to discover, evaluate, and launch AI agents from a centralized catalog. It should make it easy for business users, developers, and platform administrators to browse available agents, understand what each agent does, compare options, and access the right agent safely and quickly.

## Problem Statement
Organizations often build or adopt multiple AI agents across teams, but users struggle to find them, understand their purpose, know whether they are approved for use, and determine which agent best fits a given task. Agent information is usually scattered across docs, chat threads, demos, or code repositories. This causes duplicate work, low adoption, unclear ownership, and governance risk.

## Goals
- Provide a single searchable catalog of approved and in-development AI agents.
- Focus the catalog on internal enterprise agents only.
- Help users quickly understand an agent's purpose, inputs, outputs, and limitations.
- Enable filtering by use case, business function, data sensitivity, owner, and lifecycle status.
- Support governance with approval status, compliance metadata, and ownership visibility.
- Allow users to launch or request access to agents from the catalog.
- Give administrators a manageable workflow to create, update, review, and retire agents.

## Non-Goals
- Building the full agent runtime or orchestration layer.
- Replacing developer documentation for implementation details.
- Serving as a marketplace for third-party public agents or external vendor offerings.
- Managing fine-grained billing or chargeback in phase 1.
- Delivering Azure AD based SSO in the MVP release.

## Target Users

### Primary Users
- Business users looking for an approved agent to help with a task.
- Developers searching for reusable agents or reference implementations.
- Product owners evaluating agents for adoption within their teams.

### Secondary Users
- Platform administrators managing agent listings and metadata.
- Governance, security, and compliance reviewers verifying approvals.
- Executive stakeholders viewing adoption and catalog coverage.

## User Needs
- I can search for an agent by keyword, use case, team, or capability.
- I can understand what an agent does in under one minute.
- I can see who owns the agent and whether it is approved for production use.
- I can tell what data the agent uses and whether it handles sensitive information.
- I can launch the agent or request access with minimal friction.
- I can compare multiple agents that solve similar problems.
- I can submit a new agent or edit metadata if I am an authorized owner.

## Core User Stories
- As a business user, I want to browse agents by category so I can find tools relevant to my work.
- As a business user, I want to filter by approved status so I only see production-ready agents.
- As a developer, I want to view technical metadata and integration details so I can reuse existing work.
- As an admin, I want to review and publish agent listings so catalog content stays trustworthy.
- As a governance reviewer, I want to see risk and compliance metadata so I can validate agent readiness.
- As an owner, I want to edit agent details and lifecycle state so the catalog stays current.

## Product Scope

### Phase 1 Must-Have Features
- Home page with featured agents, categories, and search.
- Search with keyword matching across title, description, tags, owner, and capability.
- Catalog listing page with filters and sorting.
- Agent detail page with complete metadata and action buttons.
- Support for internal enterprise agent listings only.
- Role-based access control for viewer, owner, admin, and reviewer roles.
- Admin workflow to create, edit, publish, archive, and retire agent listings.
- Approval and lifecycle status badges.
- Launch or access action with support for external links, embedded routes, or request-access flow.
- Audit fields including created by, updated by, and last reviewed date.
- Deployment of the portal as a Databricks App in the development Databricks workspace.
- Lakebase PostgreSQL as the primary system-of-record database for portal data.
- Manual metadata entry screens for creating and editing agent records.
- Support for both manual metadata entry and future metadata sync from source systems.
- Single-stage approval workflow for new and updated agent listings.
- Environment-specific agent listings, with MVP support starting in `dev`.
- Analytics visibility for all users.
- No authentication in the MVP.

### Phase 2 Nice-to-Have Features
- Agent comparison view.
- Ratings, feedback, and reviews.
- Usage analytics dashboard.
- Recommended agents based on role or recent activity.
- Slack or Teams sharing.
- API for catalog integration with other enterprise portals.
- Automated sync from source systems such as Git repositories or deployment platforms.
- Azure AD integration for end-user SSO authentication.

## Functional Requirements

### 1. Catalog Discovery
- The system must provide global search accessible from every page.
- The system must catalog internal enterprise agents only.
- The system must support filtering by:
- Category
- Business function
- Lifecycle status
- Approval status
- Owner team
- Model/provider
- Data sensitivity
- Environment
- Tags
- The system must support sorting by relevance, popularity, recently updated, and alphabetical order.
- The system must paginate or infinite-scroll results with acceptable performance.

### 2. Agent Listing Metadata
Each agent entry must support the following fields:
- Agent name
- Short summary
- Detailed description
- Category and tags
- Business use cases
- Owner name and team
- Technical owner
- Lifecycle status: draft, review, approved, production, deprecated, retired
- Approval status
- Data classification
- Supported inputs
- Expected outputs
- Model/provider
- Environment, beginning with `dev` in the MVP
- Tool or system dependencies
- Authentication/access requirements
- Link to launch
- Link to documentation
- Link to source repository
- Screenshots or demo media
- Last updated date
- Last reviewed date
- Source of metadata: manual, synced, or hybrid

### 3. Agent Detail Page
- The detail page must show the most important information above the fold:
- Agent name
- Status badges
- Summary
- Primary actions such as Launch, Request Access, View Docs
- The page must include sections for overview, capabilities, limitations, data handling, ownership, technical details, and related agents.
- The page must clearly show whether the agent is approved for enterprise use.
- The page must show known limitations and disclaimers.

### 4. Submission and Administration
- Authorized users must be able to create draft listings.
- Owners must be able to edit listings they own.
- Admins must be able to publish, archive, or retire any listing.
- Reviewers must be able to approve or reject listings with comments.
- The system must preserve edit history and key audit events.
- The portal must provide a complete manual metadata entry experience for create and edit flows.
- The manual entry screen must support all fields defined in the agent metadata schema.
- The system must support agent records whose metadata is entered manually, synced from source systems, or a combination of both.
- The approval workflow must be single-stage in the MVP.

### 5. Access and Launch
- Each agent must define one primary user action:
- Launch
- Request Access
- Contact Owner
- View Demo
- If the agent requires permissions, the portal must show the access path clearly.
- If a user lacks permission, the portal must present a request flow instead of a broken launch link.

### 6. Analytics
- The system should track views, launches, search terms, and request-access events.
- All users should be able to see basic adoption metrics per agent.

### 7. Platform Architecture
- The portal must be deployed and hosted as a Databricks App in the development Databricks workspace for the MVP.
- The portal must use Lakebase PostgreSQL as its primary operational database.
- Lakebase PostgreSQL must store core catalog entities including agents, users, teams, reviews, access requests, and audit events.
- The application architecture should allow future integration with enterprise identity providers without requiring a full redesign of the data model or access layer.
- The MVP must operate without authentication.
- A future phase must support Azure AD as the identity provider and Azure RBAC for authorization.

## Non-Functional Requirements
- The portal should load the home page in under 2 seconds for typical internal users.
- Search results should return within 1 second for common queries at target scale.
- The application must support responsive layouts for desktop and tablet, with mobile-friendly browsing.
- The application must meet enterprise authentication and authorization requirements.
- The application must log key admin and review actions for auditability.
- The application should meet WCAG 2.1 AA accessibility standards.
- The application must support at least 1,000 agent records in phase 1 without noticeable degradation.
- The MVP deployment target must be the development Databricks workspace.
- The data layer must be designed around Lakebase PostgreSQL as the main persistent store.
- The MVP must be usable without authentication.
- The solution must be structured so Azure AD SSO and Azure RBAC can be introduced later without major redesign.

## Information Architecture
- Home
- Catalog
- Agent Detail
- Compare Agents
- Submit Agent
- Admin Review Queue
- My Agents
- Analytics

## Suggested Navigation
- Top navigation:
- Home
- Catalog
- Submit Agent
- My Agents
- Admin
- Global search bar
- User profile/access menu

## Key Screens

### 1. Home Page
- Featured agents
- Popular categories
- Search bar
- Recently added or updated agents
- Quick links for approved agents and new submissions

### 2. Catalog Page
- Search input
- Faceted filters
- Sort control
- Card or table view toggle
- Agent cards with name, summary, owner, tags, status, and environment

### 3. Agent Detail Page
- Header with title, summary, status, and actions
- Overview tab or section
- Technical details
- Data and compliance details
- Environment and deployment status
- Owner and support contacts
- Related agents

### 4. Submission Form
- Structured metadata form
- Full manual metadata entry for all supported agent fields
- Save draft
- Submit for review
- Validation for required fields
- Ability to mark metadata fields as manual, synced, or hybrid where applicable
- Environment selection, beginning with `dev`

### 5. Admin Review Queue
- Pending approvals list
- Reject/approve actions
- Comment history
- Review filters by owner, team, and date
- Single-stage review decision workflow

## Roles and Permissions
- MVP note: the initial release will not require authentication, but the product still defines logical roles for workflow and future authorization.
- Viewer: browse agents, launch agents, and view analytics.
- Owner: create and edit assigned agent listings.
- Reviewer: review submissions and provide approval decisions in a single-stage workflow.
- Admin: full catalog management, taxonomy management, and reporting access.
- Future state: Azure AD will serve as the identity provider and Azure RBAC will enforce role-based access.

## Data Model Overview

### Primary Data Store
- Lakebase PostgreSQL is the main database for the portal in the MVP.
- All primary catalog metadata and workflow records must be persisted in Lakebase PostgreSQL.
- The data model must support environment-specific records, beginning with `dev`.

### Core Entities
- Agent
- User
- Team
- Category
- Tag
- Review
- AccessRequest
- AuditEvent

### Example Agent Entity Fields
- `id`
- `name`
- `slug`
- `summary`
- `description`
- `status`
- `approval_status`
- `environment`
- `metadata_source`
- `owner_user_id`
- `owner_team_id`
- `technical_owner_user_id`
- `launch_url`
- `documentation_url`
- `repository_url`
- `model_provider`
- `data_classification`
- `created_at`
- `updated_at`
- `last_reviewed_at`

## Success Metrics
- 80% of catalog searches return a click on a result within the same session.
- 60% of users can find an appropriate agent within 3 minutes.
- 90% of published agents have complete ownership and compliance metadata.
- Reduction in duplicate agent requests or redundant builds over 2 quarters.
- Increase in launches or access requests from catalog traffic month over month.

## Risks and Mitigations
- Incomplete or stale agent metadata.
- Mitigation: required fields, review cadence, owner reminders, archive stale listings.
- Low trust in catalog quality.
- Mitigation: clear approval badges, reviewer workflow, audit trail.
- Poor discoverability as catalog grows.
- Mitigation: strong search relevance, faceted filters, curated featured content.
- Broken launch experiences.
- Mitigation: validate links, show permission-aware actions, monitor failures.
- Confusion caused by mixed manual and synced metadata ownership.
- Mitigation: display metadata source clearly and define field-level edit rules.

## Product Decisions
- The portal will support internal enterprise agents only.
- Agent metadata will be supported through both manual entry and sync from source systems.
- The MVP will have no authentication.
- A future phase will use Azure AD as the identity provider and Azure RBAC for authorization.
- The approval workflow will be single-stage.
- Analytics will be visible to all users.
- Environment-specific listings are required, with MVP support starting in `dev`.

## Recommended MVP Delivery

### MVP Includes
- Searchable catalog
- Filtered browse experience
- Agent detail pages
- Submission workflow
- Review and publish workflow
- Launch/request-access actions
- Basic analytics
- Hosting as a Databricks App in the dev Databricks workspace
- Lakebase PostgreSQL as the primary portal database
- No-authentication access model for the MVP
- Manual metadata entry screens covering all supported metadata fields
- Environment-aware listings with initial support for `dev`

### MVP Excludes
- Ratings and reviews
- Personalized recommendations
- Advanced comparison workflows
- Azure AD SSO authentication
- Azure RBAC enforcement

## Acceptance Criteria
- Users can search and filter the catalog and open an agent detail page successfully.
- Every published agent has required ownership, status, and access metadata.
- Admins can approve and publish a submitted agent without engineering support.
- Users see an appropriate action for each agent: launch, request access, or contact owner.
- Audit history is recorded for create, edit, submit, approve, reject, publish, archive, and retire actions.
- Users can manually create and edit agent records through a complete metadata form.
- Users can view analytics without needing elevated permissions.
- Users can identify the environment associated with each listed agent.
- The approval process operates as a single-stage workflow.

## Future Enhancements
- AI-assisted agent recommendations
- Semantic search over agent capabilities
- Automatic metadata ingestion from deployment systems
- Catalog health scoring for stale or incomplete listings
- Integration with internal portals and collaboration tools
- Azure AD integration to enable SSO authentication for end users
