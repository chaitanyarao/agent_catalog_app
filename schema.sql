CREATE SCHEMA IF NOT EXISTS agent_catalog;

CREATE TABLE IF NOT EXISTS agent_catalog.teams (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_catalog.users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    team_id BIGINT REFERENCES agent_catalog.teams(id),
    role_name TEXT NOT NULL DEFAULT 'viewer',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_catalog.categories (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_catalog.business_functions (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_catalog.tags (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_catalog.agents (
    id BIGSERIAL PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    summary TEXT NOT NULL,
    description TEXT,
    category_id BIGINT REFERENCES agent_catalog.categories(id),
    owner_user_id BIGINT REFERENCES agent_catalog.users(id),
    owner_team_id BIGINT REFERENCES agent_catalog.teams(id),
    technical_owner_user_id BIGINT REFERENCES agent_catalog.users(id),
    status TEXT NOT NULL CHECK (status IN ('draft', 'review', 'approved', 'production', 'deprecated', 'retired')),
    approval_status TEXT NOT NULL CHECK (approval_status IN ('not_submitted', 'pending_review', 'approved', 'rejected')),
    metadata_source TEXT NOT NULL CHECK (metadata_source IN ('manual', 'synced', 'hybrid')),
    environment TEXT NOT NULL CHECK (environment IN ('dev', 'test', 'prod')),
    data_classification TEXT,
    supported_inputs TEXT,
    expected_outputs TEXT,
    model_provider TEXT,
    tool_dependencies TEXT,
    authentication_requirements TEXT,
    launch_url TEXT,
    documentation_url TEXT,
    repository_url TEXT,
    limitations TEXT,
    primary_action TEXT NOT NULL DEFAULT 'Launch' CHECK (primary_action IN ('Launch', 'Request Access', 'Contact Owner', 'View Demo')),
    last_reviewed_at TIMESTAMPTZ,
    published_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE agent_catalog.agents
ADD COLUMN IF NOT EXISTS business_function_id BIGINT REFERENCES agent_catalog.business_functions(id);

CREATE TABLE IF NOT EXISTS agent_catalog.agent_tags (
    agent_id BIGINT NOT NULL REFERENCES agent_catalog.agents(id) ON DELETE CASCADE,
    tag_id BIGINT NOT NULL REFERENCES agent_catalog.tags(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (agent_id, tag_id)
);

CREATE TABLE IF NOT EXISTS agent_catalog.reviews (
    id BIGSERIAL PRIMARY KEY,
    agent_id BIGINT NOT NULL REFERENCES agent_catalog.agents(id) ON DELETE CASCADE,
    reviewer_user_id BIGINT REFERENCES agent_catalog.users(id),
    decision TEXT NOT NULL CHECK (decision IN ('approved', 'rejected')),
    comment TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_catalog.access_requests (
    id BIGSERIAL PRIMARY KEY,
    agent_id BIGINT NOT NULL REFERENCES agent_catalog.agents(id) ON DELETE CASCADE,
    requester_user_id BIGINT REFERENCES agent_catalog.users(id),
    request_status TEXT NOT NULL CHECK (request_status IN ('submitted', 'approved', 'rejected', 'cancelled')),
    requested_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS agent_catalog.audit_events (
    id BIGSERIAL PRIMARY KEY,
    entity_type TEXT NOT NULL,
    entity_id BIGINT NOT NULL,
    event_name TEXT NOT NULL,
    actor_user_id BIGINT REFERENCES agent_catalog.users(id),
    event_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_catalog.analytics_events (
    id BIGSERIAL PRIMARY KEY,
    agent_id BIGINT REFERENCES agent_catalog.agents(id) ON DELETE CASCADE,
    event_name TEXT NOT NULL,
    event_payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_agents_status ON agent_catalog.agents(status);
CREATE INDEX IF NOT EXISTS idx_agents_environment ON agent_catalog.agents(environment);
CREATE INDEX IF NOT EXISTS idx_agents_metadata_source ON agent_catalog.agents(metadata_source);
CREATE INDEX IF NOT EXISTS idx_agents_business_function ON agent_catalog.agents(business_function_id);
CREATE INDEX IF NOT EXISTS idx_reviews_agent_id ON agent_catalog.reviews(agent_id);
CREATE INDEX IF NOT EXISTS idx_access_requests_agent_id ON agent_catalog.access_requests(agent_id);
CREATE INDEX IF NOT EXISTS idx_audit_events_entity ON agent_catalog.audit_events(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_analytics_events_agent_id ON agent_catalog.analytics_events(agent_id);
CREATE INDEX IF NOT EXISTS idx_analytics_events_name ON agent_catalog.analytics_events(event_name);

INSERT INTO agent_catalog.categories (name, description)
VALUES
    ('Operations', 'Agents that improve internal operational workflows and execution.'),
    ('Engineering', 'Agents that support software delivery, diagnostics, and technical productivity.'),
    ('Analytics', 'Agents that help users analyze data, trends, and business performance.'),
    ('Knowledge Management', 'Agents that organize, retrieve, and summarize enterprise knowledge.'),
    ('Customer Support', 'Agents that assist with support operations and issue resolution.')
ON CONFLICT (name) DO NOTHING;

INSERT INTO agent_catalog.business_functions (name, description)
VALUES
    ('Manufacturing', 'Factory, plant, and production support workflows.'),
    ('Supply Chain', 'Procurement, logistics, and inventory workflows.'),
    ('Aftermarket', 'Service, support, and field operations workflows.'),
    ('Finance', 'Planning, reporting, and financial operations workflows.'),
    ('IT', 'Enterprise technology operations and platform workflows.'),
    ('Data and Analytics', 'Data engineering, BI, and analytics workflows.')
ON CONFLICT (name) DO NOTHING;

INSERT INTO agent_catalog.tags (name)
VALUES
    ('internal-only'),
    ('dev'),
    ('manual-metadata'),
    ('review-required'),
    ('enterprise-approved')
ON CONFLICT (name) DO NOTHING;
