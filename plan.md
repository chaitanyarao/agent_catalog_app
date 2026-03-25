# Agent Catalog Portal User Stories Plan

## Story Summary Table

| Story # | Title | Primary Outcome | Depends On |
| --- | --- | --- | --- |
| US-01 | Databricks App Foundation | Establish the portal as a Databricks App in the dev workspace | None |
| US-02 | Lakebase PostgreSQL Schema | Create the primary persistence layer for catalog and workflow data | US-01 |
| US-03 | Core Catalog API and Data Access | Expose CRUD and query services backed by Lakebase PostgreSQL | US-02 |
| US-04 | Internal Agent Data Model and Taxonomy | Define metadata model, controlled values, and internal-only constraints | US-02 |
| US-05 | Home and Global Navigation | Deliver landing page, global search entry point, and top-level navigation | US-03, US-04 |
| US-06 | Catalog Search, Filter, and Sort | Let users discover agents by keyword, filters, and environment | US-03, US-04, US-05 |
| US-07 | Agent Detail Experience | Show complete agent metadata, status, environment, and launch actions | US-03, US-04, US-06 |
| US-08 | Manual Metadata Entry Form | Provide full create/edit screens for manual agent metadata entry | US-03, US-04 |
| US-09 | Draft Save and Edit Workflow | Allow owners to create drafts and return to edit them | US-03, US-08 |
| US-10 | Single-Stage Review and Publish Flow | Enable review, approval, rejection, publish, archive, and retire actions | US-03, US-09 |
| US-11 | Launch and Access Action Handling | Route users to launch, request access, contact owner, or demo actions | US-07, US-10 |
| US-12 | Analytics Capture and Visibility | Track usage events and expose basic analytics to all users | US-03, US-06, US-07, US-11 |
| US-13 | Environment-Aware Listings | Support environment metadata and `dev` visibility in MVP | US-04, US-06, US-07, US-08 |
| US-14 | Sync-Ready Metadata Source Handling | Support manual, synced, and hybrid metadata source flags and rules | US-03, US-04, US-08 |
| US-15 | Audit Trail and Operational Readiness | Persist audit events and validate MVP readiness criteria | US-10, US-11, US-12, US-14 |

## Delivery Notes
- The MVP operates without authentication.
- The portal supports internal enterprise agents only.
- All stories assume deployment to the development Databricks workspace.
- Azure AD SSO and Azure RBAC are future enhancements and are not part of this plan.

## Detailed User Stories

### US-01: Databricks App Foundation
**User story**
As a platform administrator, I want the portal deployed as a Databricks App in the dev workspace so the MVP has an approved hosting foundation.

**Acceptance criteria**
- The app is deployable to the development Databricks workspace.
- The application has environment-specific configuration for the `dev` deployment.
- The app can load a basic shell page successfully in the target workspace.

**Dependencies**
- None

### US-02: Lakebase PostgreSQL Schema
**User story**
As a platform administrator, I want Lakebase PostgreSQL configured as the main database so the portal has a reliable system of record.

**Acceptance criteria**
- Core tables exist for agents, teams, users, reviews, access requests, and audit events.
- The schema supports environment and metadata source fields.
- The application can connect to Lakebase PostgreSQL from the Databricks App.

**Dependencies**
- US-01

### US-03: Core Catalog API and Data Access
**User story**
As a developer, I want a core service layer for catalog read and write operations so UI workflows use a consistent backend contract.

**Acceptance criteria**
- The service supports create, read, update, list, and status change operations.
- Query endpoints support keyword search, filter inputs, sort order, and pagination.
- Validation enforces internal-only agent records and required metadata fields.

**Dependencies**
- US-02

### US-04: Internal Agent Data Model and Taxonomy
**User story**
As a product owner, I want a defined metadata model and taxonomy so all catalog entries are structured consistently for internal agents.

**Acceptance criteria**
- Required metadata fields are defined from the PRD.
- Controlled values exist for status, approval status, metadata source, and environment.
- The model explicitly excludes external or vendor marketplace listings from MVP scope.

**Dependencies**
- US-02

### US-05: Home and Global Navigation
**User story**
As a user, I want a clear landing page and navigation model so I can quickly start browsing the catalog.

**Acceptance criteria**
- The home page includes featured agents, popular categories, recent updates, and entry points into the catalog.
- Global search is accessible from the main navigation.
- Navigation links align with the PRD information architecture.

**Dependencies**
- US-03
- US-04

### US-06: Catalog Search, Filter, and Sort
**User story**
As a user, I want to search and filter the catalog so I can find the right internal agent quickly.

**Acceptance criteria**
- Users can search by keyword across core metadata fields.
- Users can filter by category, business function, lifecycle status, approval status, owner team, provider, data sensitivity, environment, and tags.
- Users can sort by relevance, popularity, recently updated, and alphabetical order.

**Dependencies**
- US-03
- US-04
- US-05

### US-07: Agent Detail Experience
**User story**
As a user, I want a complete agent detail page so I can evaluate an agent before using it.

**Acceptance criteria**
- The page displays summary, status badges, environment, ownership, data handling, technical details, and limitations.
- The page clearly indicates whether the agent is approved for enterprise use.
- The page surfaces the primary action for the agent.

**Dependencies**
- US-03
- US-04
- US-06

### US-08: Manual Metadata Entry Form
**User story**
As an owner, I want a complete manual metadata entry screen so I can create and maintain agent listings directly in the portal.

**Acceptance criteria**
- The create/edit form supports all metadata fields defined in the PRD.
- The form supports environment selection with `dev` in MVP.
- The form supports metadata source designation as manual, synced, or hybrid where applicable.
- Required fields are validated before submission.

**Dependencies**
- US-03
- US-04

### US-09: Draft Save and Edit Workflow
**User story**
As an owner, I want to save agent listings as drafts and return later so I can complete metadata entry over time.

**Acceptance criteria**
- Owners can create a draft listing without publishing it.
- Drafts can be reopened and edited.
- Draft status is visible in listing and detail views.

**Dependencies**
- US-03
- US-08

### US-10: Single-Stage Review and Publish Flow
**User story**
As a reviewer or admin, I want a single-stage approval workflow so agent listings can be reviewed and published efficiently.

**Acceptance criteria**
- Submitted listings can be approved or rejected in one review stage.
- Approved listings can be published.
- Admins can archive or retire listings after publication.
- Review comments and status transitions are stored.

**Dependencies**
- US-03
- US-09

### US-11: Launch and Access Action Handling
**User story**
As a user, I want each agent to present the correct primary action so I can launch or access it without confusion.

**Acceptance criteria**
- Each agent supports one of these primary actions: Launch, Request Access, Contact Owner, or View Demo.
- Broken or unavailable launch paths are not shown as successful launch actions.
- Access guidance is visible when permissions or manual steps are required.

**Dependencies**
- US-07
- US-10

### US-12: Analytics Capture and Visibility
**User story**
As a user, I want to see basic usage analytics so I can understand adoption and engagement for cataloged agents.

**Acceptance criteria**
- The system captures views, launches, search terms, and access-request events.
- Basic analytics are displayed to all users.
- Analytics are available at least on relevant listing or detail experiences.

**Dependencies**
- US-03
- US-06
- US-07
- US-11

### US-13: Environment-Aware Listings
**User story**
As a user, I want to see the environment associated with an agent so I know whether it is available in `dev` and can distinguish later environments.

**Acceptance criteria**
- Agent records include environment metadata.
- Catalog results and detail pages display the environment.
- Filtering by environment works in the catalog.
- MVP support begins with `dev`.

**Dependencies**
- US-04
- US-06
- US-07
- US-08

### US-14: Sync-Ready Metadata Source Handling
**User story**
As a platform administrator, I want metadata source handling built into the model so manual and future synced data can coexist cleanly.

**Acceptance criteria**
- Records support manual, synced, and hybrid metadata source values.
- The UI shows the metadata source for each record.
- The design leaves room for future sync workflows without reworking the core model.

**Dependencies**
- US-03
- US-04
- US-08

### US-15: Audit Trail and Operational Readiness
**User story**
As an administrator, I want auditability and MVP readiness validation so the portal can be operated with confidence.

**Acceptance criteria**
- Audit events are stored for create, edit, submit, approve, reject, publish, archive, and retire actions.
- Key MVP flows are verified against the PRD acceptance criteria.
- The release plan confirms no-auth MVP behavior, Databricks hosting, and Lakebase PostgreSQL persistence.

**Dependencies**
- US-10
- US-11
- US-12
- US-14

## Suggested Implementation Sequence
1. US-01
2. US-02
3. US-03 and US-04
4. US-05 and US-08
5. US-06, US-09, and US-14
6. US-07 and US-13
7. US-10
8. US-11 and US-12
9. US-15
