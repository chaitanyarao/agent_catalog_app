from __future__ import annotations

from typing import Any


def _layout(title: str, body: str) -> str:
    nav = """
    <nav class="topnav">
      <div class="links">
        <a href="/">Home</a>
        <a href="/catalog">Catalog</a>
        <a href="/analytics">Analytics</a>
        <a href="/submit-agent">Submit AI App</a>
        <a href="/my-agents">My AI Apps</a>
        <a href="/admin">Admin</a>
        <a href="/docs">API Docs</a>
      </div>
    </nav>
    """
    return f"""
    <html>
      <head>
        <title>{title}</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <style>
          :root {{
            --ink: #111111;
            --muted: #555555;
            --line: #d9d9d9;
            --panel: #ffffff;
            --bg1: #f3f3f3;
            --bg2: #ececec;
            --accent: #c8102e;
            --accent-2: #8f1027;
            --chip: #f7f1f2;
            --chip-ink: #7f1d2d;
          }}
          * {{ box-sizing: border-box; }}
          body {{
            margin: 0;
            font-family: "Helvetica Neue", Arial, sans-serif;
            color: var(--ink);
            background:
              linear-gradient(180deg, #ffffff 0, #ffffff 112px, transparent 112px),
              linear-gradient(180deg, var(--bg1), var(--bg2));
          }}
          .shell {{
            max-width: 1240px;
            margin: 0 auto;
            padding: 0 24px 32px;
          }}
          .topnav {{
            display: flex;
            justify-content: flex-end;
            gap: 18px;
            align-items: center;
            margin: 0 0 28px;
            padding: 18px 0;
            background: #ffffff;
            border-bottom: 1px solid #e8e8e8;
          }}
          .links {{
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
          }}
          .links a {{
            text-decoration: none;
            color: #222222;
            font-weight: 700;
            font-size: 0.95rem;
          }}
          .hero, .panel {{
            background: var(--panel);
            border-radius: 0;
            padding: 32px;
            border: 1px solid #e5e5e5;
            box-shadow: 0 10px 26px rgba(17, 17, 17, 0.05);
          }}
          .hero {{
            display: block;
            margin-bottom: 28px;
            border-top: 6px solid var(--accent);
          }}
          h1, h2, h3 {{
            margin-top: 0;
            color: #111111;
            line-height: 1.05;
          }}
          h1 {{
            font-size: clamp(2.3rem, 5vw, 4rem);
            letter-spacing: -0.03em;
            max-width: 11ch;
          }}
          h2 {{
            font-size: clamp(1.5rem, 3vw, 2.2rem);
            letter-spacing: -0.02em;
          }}
          h3 {{
            font-size: 1.15rem;
          }}
          p {{ color: var(--muted); line-height: 1.65; }}
          .searchbar {{
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
            margin-top: 18px;
          }}
          input[type=text], select {{
            flex: 1 1 320px;
            border: 1px solid var(--line);
            border-radius: 0;
            padding: 14px 16px;
            font-size: 1rem;
            min-height: 52px;
            background: #ffffff;
          }}
          button, .button {{
            border: none;
            border-radius: 0;
            padding: 14px 20px;
            background: var(--accent);
            color: white;
            font-weight: 700;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            font-size: 0.86rem;
          }}
          .secondary {{
            background: #ffffff;
            color: #111111;
            border: 1px solid #111111;
          }}
          .grid {{
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 20px;
          }}
          .card {{
            border: 1px solid var(--line);
            border-radius: 0;
            padding: 22px;
            background: #ffffff;
          }}
          .chips {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 10px;
          }}
          .chip {{
            padding: 6px 10px;
            border-radius: 2px;
            background: var(--chip);
            color: var(--chip-ink);
            font-size: 0.88rem;
            font-weight: 600;
          }}
          .metrics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 14px;
          }}
          .metric {{
            border: 1px solid var(--line);
            border-radius: 0;
            padding: 18px;
            background: #fafafa;
            min-height: 118px;
          }}
          .metric strong {{
            display: block;
            font-size: 0.95rem;
            line-height: 1.3;
            overflow-wrap: anywhere;
          }}
          .metric p {{
            margin: 12px 0 0;
            overflow-wrap: anywhere;
          }}
          .muted {{ color: var(--muted); }}
          .catalog-list {{
            display: grid;
            gap: 14px;
          }}
          .form-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 16px;
          }}
          .field {{
            display: flex;
            flex-direction: column;
            gap: 8px;
            min-width: 0;
          }}
          .select-field {{
            grid-column: 1 / -1;
          }}
          .field label {{
            font-weight: 700;
            font-size: 0.95rem;
          }}
          .field input,
          .field select,
          .field textarea {{
            width: 100%;
            border: 1px solid var(--line);
            border-radius: 0;
            padding: 12px 14px;
            font: inherit;
            background: #fff;
          }}
          .field select {{
            display: block;
            min-height: 52px;
            height: 52px;
            max-height: 52px;
            line-height: 1;
            white-space: nowrap;
            overflow: hidden;
            overflow-y: hidden;
            text-overflow: ellipsis;
            appearance: none;
            -webkit-appearance: none;
            -moz-appearance: none;
            background-image:
              linear-gradient(45deg, transparent 50%, #555555 50%),
              linear-gradient(135deg, #555555 50%, transparent 50%);
            background-position:
              calc(100% - 22px) calc(50% - 3px),
              calc(100% - 16px) calc(50% - 3px);
            background-size: 6px 6px, 6px 6px;
            background-repeat: no-repeat;
            padding-right: 40px;
          }}
          .field textarea {{
            min-height: 120px;
            resize: vertical;
          }}
          .full {{
            grid-column: 1 / -1;
          }}
          .actions {{
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
            margin-top: 12px;
          }}
          .banner {{
            margin-bottom: 18px;
            padding: 14px 16px;
            border-radius: 0;
            background: #f7f1f2;
            border-left: 4px solid var(--accent);
            color: #651827;
            font-weight: 600;
          }}
          .catalog-item {{
            border: 1px solid var(--line);
            border-radius: 0;
            padding: 22px;
            background: white;
          }}
          .catalog-meta {{
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 10px;
          }}
          @media (max-width: 900px) {{
            .hero, .grid, .metrics, .form-grid {{
              grid-template-columns: 1fr;
            }}
            .topnav {{
              align-items: flex-start;
              flex-direction: column;
              padding-bottom: 22px;
            }}
          }}
        </style>
      </head>
      <body>
        <div class="shell">
          {nav}
          {body}
        </div>
      </body>
    </html>
    """


def render_home_page(
    *,
    config: dict[str, Any],
    featured_agents: list[dict[str, Any]],
    categories: list[dict[str, Any]],
) -> str:
    featured_html = "".join(
        f"""
        <div class="card">
          <h3>{agent["name"]}</h3>
          <p>{agent["summary"]}</p>
          <div class="chips">
            <span class="chip">{agent.get("category") or "Uncategorized"}</span>
            <span class="chip">{agent.get("environment", "dev")}</span>
            <span class="chip">{agent.get("status", "draft")}</span>
          </div>
          <div class="actions" style="margin-top: 16px;">
            <a class="button secondary" href="/agents/{agent['id']}">View Details</a>
          </div>
        </div>
        """
        for agent in featured_agents
    ) or '<div class="card"><h3>No featured AI apps yet</h3><p>US-06 will populate richer discovery results as catalog records are added.</p></div>'

    categories_html = "".join(
        f"""
        <div class="card">
          <h3>{category["name"]}</h3>
          <p>{category.get("description") or "Internal enterprise category."}</p>
          <a class="button secondary" href="/catalog?category={category['name']}">Browse Category</a>
        </div>
        """
        for category in categories[:3]
    )

    body = f"""
    <section class="hero">
      <div>
        <h1>Discover the right internal AI app in one place.</h1>
        <p>
          Browse approved and in-progress AI apps, understand ownership and readiness,
          and jump into the catalog from a single Databricks-hosted portal.
        </p>
        <form class="searchbar" method="get" action="/catalog">
          <input type="text" name="q" placeholder="Search by AI app, team, category, or capability" />
          <button type="submit">Search Catalog</button>
        </form>
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Featured AI Apps</h2>
      <div class="grid">{featured_html}</div>
    </section>

    <section class="panel">
      <h2>Popular Categories</h2>
      <div class="grid">{categories_html}</div>
    </section>
    """
    return _layout("AI Apps Catalog Portal", body)


def render_catalog_page(
    *,
    filters: dict[str, Any],
    agents: list[dict[str, Any]],
    total: int,
    taxonomy: dict[str, Any],
) -> str:
    selected_category = filters.get("category") or ""
    selected_business_function = filters.get("business_function") or ""
    selected_environment = filters.get("environment") or ""
    selected_status = filters.get("status") or ""
    selected_metadata_source = filters.get("metadata_source") or ""
    selected_sort = filters.get("sort") or "recently_updated"
    q = filters.get("q") or ""

    category_options = "".join(
        f'<option value="{item["name"]}" {"selected" if item["name"] == selected_category else ""}>{item["name"]}</option>'
        for item in taxonomy.get("categories", [])
    )
    business_function_options = "".join(
        f'<option value="{item["name"]}" {"selected" if item["name"] == selected_business_function else ""}>{item["name"]}</option>'
        for item in taxonomy.get("business_functions", [])
    )
    environment_options = "".join(
        f'<option value="{value}" {"selected" if value == selected_environment else ""}>{value}</option>'
        for value in taxonomy.get("controlled_values", {}).get("environment", [])
    )
    status_options = "".join(
        f'<option value="{value}" {"selected" if value == selected_status else ""}>{value}</option>'
        for value in taxonomy.get("controlled_values", {}).get("status", [])
    )
    metadata_source_options = "".join(
        f'<option value="{value}" {"selected" if value == selected_metadata_source else ""}>{value}</option>'
        for value in taxonomy.get("controlled_values", {}).get("metadata_source", [])
    )
    sort_options = "".join(
        f'<option value="{value}" {"selected" if value == selected_sort else ""}>{value.replace("_", " ").title()}</option>'
        for value in ["recently_updated", "alphabetical", "status", "name"]
    )

    items = "".join(
        f"""
        <div class="catalog-item">
          <h3><a href="/agents/{agent['id']}" style="color: inherit; text-decoration: none;">{agent["name"]}</a></h3>
          <p>{agent["summary"]}</p>
          <div class="catalog-meta">
            <span class="chip">{agent.get("category") or "Uncategorized"}</span>
            <span class="chip">{agent.get("business_function") or "Unassigned function"}</span>
            <span class="chip">{agent.get("environment", "dev")}</span>
            <span class="chip">{agent.get("status", "draft")}</span>
          </div>
          <div style="margin-top: 14px;">
            <a class="button secondary" href="/agents/{agent['id']}">View Details</a>
          </div>
        </div>
        """
        for agent in agents
    ) or '<div class="catalog-item"><h3>No AI apps found</h3><p>Try a broader keyword or add catalog records through the API.</p></div>'

    body = f"""
    <section class="panel" style="margin-bottom: 24px;">
      <h1>Search the internal AI apps catalog</h1>
      <form class="searchbar" method="get" action="/catalog">
        <input type="text" name="q" value="{q}" placeholder="Search AI apps, owners, teams, and tags" />
        <select name="category">
          <option value="">All categories</option>
          {category_options}
        </select>
        <select name="business_function">
          <option value="">All business functions</option>
          {business_function_options}
        </select>
        <select name="environment">
          <option value="">All environments</option>
          {environment_options}
        </select>
        <select name="status">
          <option value="">All statuses</option>
          {status_options}
        </select>
        <select name="metadata_source">
          <option value="">All sources</option>
          {metadata_source_options}
        </select>
        <select name="sort">
          {sort_options}
        </select>
        <button type="submit">Search</button>
      </form>
      <p class="muted" style="margin-top: 14px;">{total} result(s)</p>
    </section>

    <section class="panel">
      <div class="catalog-list">
        {items}
      </div>
    </section>
    """
    return _layout("Catalog", body)


def render_placeholder_page(title: str, description: str) -> str:
    body = f"""
    <section class="panel">
      <p class="muted">{title}</p>
      <h1>{title}</h1>
      <p>{description}</p>
      <a class="button" href="/catalog">Go to Catalog</a>
    </section>
    """
    return _layout(title, body)


def render_my_agents_page(
    *,
    drafts: list[dict[str, Any]],
    recently_updated: list[dict[str, Any]],
    banner: str | None = None,
) -> str:
    banner_html = f'<div class="banner">{banner}</div>' if banner else ""

    def _cards(items: list[dict[str, Any]], empty_title: str, empty_text: str) -> str:
        rendered_items: list[str] = []
        for agent in items:
            submit_action = ""
            if agent.get("status") == "draft":
                submit_action = f"""
                <form method="post" action="/agents/{agent['id']}/review" style="margin: 0;">
                  <input type="hidden" name="action" value="submit" />
                  <input type="hidden" name="reviewer_name" value="Portal Reviewer" />
                  <input type="hidden" name="reviewer_email" value="" />
                  <input type="hidden" name="comment" value="Submitted from My AI Apps workspace." />
                  <button type="submit">Submit for Review</button>
                </form>
                """

            rendered_items.append(
                f"""
                <div class="catalog-item">
                  <h3>{agent["name"]}</h3>
                  <p>{agent["summary"]}</p>
                  <div class="catalog-meta">
                    <span class="chip">{agent.get("status", "draft")}</span>
                    <span class="chip">{agent.get("approval_status", "not_submitted")}</span>
                    <span class="chip">{agent.get("environment", "dev")}</span>
                    <span class="chip">{agent.get("owner_team") or "Unassigned team"}</span>
                  </div>
                  <p class="muted" style="margin-top: 12px;">Last updated: {agent.get("updated_at") or "Unknown"}</p>
                  <div class="actions">
                    <a class="button" href="/agents/{agent['id']}/edit">Resume Editing</a>
                    {submit_action}
                    <a class="button secondary" href="/agents/{agent['id']}">View Details</a>
                  </div>
                </div>
                """
            )
        return "".join(rendered_items) or f'<div class="catalog-item"><h3>{empty_title}</h3><p>{empty_text}</p></div>'

    body = f"""
    <section class="panel" style="margin-bottom: 24px;">
      <h1>My AI Apps</h1>
      <p>Save listings as drafts, return later, and pick up metadata entry where you left off. In the no-auth MVP, this page shows all draft and recently updated records.</p>
      {banner_html}
      <div class="actions">
        <a class="button" href="/submit-agent">Create New Draft</a>
        <a class="button secondary" href="/catalog?status=draft">Browse Drafts in Catalog</a>
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Draft Listings</h2>
      <div class="catalog-list">
        {_cards(drafts, "No draft AI apps yet", "Create a new draft to start building an AI app listing.")}
      </div>
    </section>

    <section class="panel">
      <h2>Recently Updated Listings</h2>
      <div class="catalog-list">
        {_cards(recently_updated, "No recent AI app updates", "Updated listings will appear here once owners start saving metadata changes.")}
      </div>
    </section>
    """
    return _layout("My AI Apps", body)


def render_admin_page(
    *,
    review_queue: list[dict[str, Any]],
    published_agents: list[dict[str, Any]],
    archived_agents: list[dict[str, Any]],
    analytics: dict[str, Any],
    config: dict[str, Any],
    banner: str | None = None,
) -> str:
    banner_html = f'<div class="banner">{banner}</div>' if banner else ""

    def _cards(items: list[dict[str, Any]], empty_title: str, empty_text: str, section: str) -> str:
        rendered_items: list[str] = []
        for agent in items:
            review_link = ""
            if section == "queue":
                review_link = f'<a class="button" href="/agents/{agent["id"]}/review">Review Listing</a>'
            rendered_items.append(
                f"""
                <div class="catalog-item">
                  <h3>{agent["name"]}</h3>
                  <p>{agent["summary"]}</p>
                  <div class="catalog-meta">
                    <span class="chip">{agent.get("status", "draft")}</span>
                    <span class="chip">{agent.get("approval_status", "not_submitted")}</span>
                    <span class="chip">{agent.get("environment", "dev")}</span>
                  </div>
                  <div class="actions" style="margin-top: 16px;">
                    <a class="button secondary" href="/agents/{agent['id']}">Open Details</a>
                    {review_link}
                  </div>
                </div>
                """
            )
        return "".join(rendered_items) or f'<div class="catalog-item"><h3>{empty_title}</h3><p>{empty_text}</p></div>'

    body = f"""
    <section class="panel" style="margin-bottom: 24px;">
      <h1>Admin</h1>
      <p>Single-stage review lets admins approve or reject submitted listings, publish approved records, and archive or retire listings after publication.</p>
      {banner_html}
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Pending Review Queue</h2>
      <div class="catalog-list">
        {_cards(review_queue, "No listings waiting for review", "Submitted AI apps will appear here when owners send them for approval.", "queue")}
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Published Listings</h2>
      <div class="catalog-list">
        {_cards(published_agents, "No published listings yet", "Approved listings can be published once review is complete.", "published")}
      </div>
    </section>

    <section class="panel">
      <h2>Archived Listings</h2>
      <div class="catalog-list">
        {_cards(archived_agents, "No archived listings yet", "Archived listings remain visible here for operational follow-up.", "archived")}
      </div>
    </section>

    <section class="panel" style="margin-top: 24px;">
      <h2>Operational Readiness</h2>
      <div class="metrics">
        <div class="metric">
          <strong>No-Auth MVP</strong>
          <p>Confirmed</p>
        </div>
        <div class="metric">
          <strong>Databricks Hosting</strong>
          <p>{config.get("app_env", "dev")}</p>
        </div>
        <div class="metric">
          <strong>Lakebase Persistence</strong>
          <p>{"Connected" if config.get("has_pg_env") else "Config pending"}</p>
        </div>
        <div class="metric">
          <strong>Total Searches</strong>
          <p>{analytics.get("searches", 0)}</p>
        </div>
      </div>
      <p class="muted" style="margin-top: 16px;">This checklist reflects the MVP assumptions from the PRD and the current operational status of the Databricks-hosted portal.</p>
    </section>
    """
    return _layout("Admin", body)


def render_review_page(*, agent: dict[str, Any], reviews: list[dict[str, Any]], error: str | None = None, success: str | None = None) -> str:
    history = "".join(
        f"""
        <div class="card">
          <h3>{review["decision"].title()}</h3>
          <p>{review.get("comment") or "No review comment was provided."}</p>
          <p class="muted">By {review.get("reviewer_name") or "Portal Reviewer"} on {review.get("created_at")}</p>
        </div>
        """
        for review in reviews
    ) or '<div class="card"><h3>No review history yet</h3><p>Review decisions and comments will appear here after the first approval or rejection.</p></div>'

    banner = ""
    if error:
        banner = f'<div class="banner" style="background:#fff3f0;border-color:#f3cbc2;color:#9b2d1f;">{error}</div>'
    elif success:
        banner = f'<div class="banner">{success}</div>'

    body = f"""
    <section class="panel" style="margin-bottom: 24px;">
      <p class="muted">Single-Stage Review</p>
      <h1>Review {agent["name"]}</h1>
      <p>{agent["summary"]}</p>
      {banner}
      <div class="chips">
        <span class="chip">{agent.get("status", "draft")}</span>
        <span class="chip">{agent.get("approval_status", "not_submitted")}</span>
        <span class="chip">{agent.get("environment", "dev")}</span>
      </div>
      <div class="actions" style="margin-top: 16px;">
        <a class="button secondary" href="/agents/{agent['id']}">Open Detail Page</a>
        <a class="button secondary" href="/admin">Back to Admin</a>
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Review Actions</h2>
      <p>Use this queue to submit a draft for review, approve or reject it, publish it, or archive and retire it after publication.</p>
      <form method="post" action="/agents/{agent['id']}/review">
        <div class="form-grid">
          <div class="field select-field">
            <label for="action">Lifecycle Action</label>
            <select id="action" name="action" size="1" required>
              <option value="submit">Submit for Review</option>
              <option value="approve">Approve</option>
              <option value="reject">Reject</option>
              <option value="publish">Publish</option>
              <option value="archive">Archive</option>
              <option value="retire">Retire</option>
            </select>
          </div>
          <div class="field">
            <label for="reviewer_name">Reviewer Name</label>
            <input id="reviewer_name" name="reviewer_name" value="Portal Reviewer" required />
          </div>
          <div class="field">
            <label for="reviewer_email">Reviewer Email</label>
            <input id="reviewer_email" name="reviewer_email" placeholder="reviewer@internal.local" />
          </div>
          <div class="field full">
            <label for="comment">Review Comment</label>
            <textarea id="comment" name="comment" placeholder="Capture approval notes, rejection feedback, or archive/retire context"></textarea>
          </div>
        </div>
        <div class="actions">
          <button type="submit">Apply Action</button>
        </div>
      </form>
    </section>

    <section class="panel">
      <h2>Review History</h2>
      <div class="catalog-list">
        {history}
      </div>
    </section>
    """
    return _layout(f"Review {agent['name']}", body)


def render_analytics_page(*, analytics: dict[str, Any], top_agents: list[dict[str, Any]]) -> str:
    cards = "".join(
        f"""
        <div class="catalog-item">
          <h3>{agent["name"]}</h3>
          <p>{agent["summary"]}</p>
          <div class="catalog-meta">
            <span class="chip">{agent.get("environment", "dev")}</span>
            <span class="chip">{agent.get("status", "draft")}</span>
          </div>
          <div class="actions" style="margin-top: 16px;">
            <a class="button secondary" href="/agents/{agent['id']}">Open Details</a>
          </div>
        </div>
        """
        for agent in top_agents
    ) or '<div class="catalog-item"><h3>No tracked AI app activity yet</h3><p>Usage analytics will populate as users browse and use the portal.</p></div>'

    body = f"""
    <section class="panel" style="margin-bottom: 24px;">
      <h1>Analytics</h1>
      <p>Basic engagement analytics are visible to all users in the MVP. The portal tracks catalog searches, AI app views, launches, demos, contact-owner actions, and access requests.</p>
      <div class="metrics">
        <div class="metric"><strong>Views</strong><p>{analytics.get("views", 0)}</p></div>
        <div class="metric"><strong>Launches</strong><p>{analytics.get("launches", 0)}</p></div>
        <div class="metric"><strong>Searches</strong><p>{analytics.get("searches", 0)}</p></div>
        <div class="metric"><strong>Access Requests</strong><p>{analytics.get("access_requests", 0)}</p></div>
        <div class="metric"><strong>Contact Owner</strong><p>{analytics.get("contact_owner", 0)}</p></div>
        <div class="metric"><strong>View Demo</strong><p>{analytics.get("view_demo", 0)}</p></div>
      </div>
    </section>

    <section class="panel">
      <h2>Recently Active AI Apps</h2>
      <div class="catalog-list">{cards}</div>
    </section>
    """
    return _layout("Analytics", body)


def render_action_result_page(*, agent: dict[str, Any], result: dict[str, Any], access_requests: list[dict[str, Any]]) -> str:
    access_html = "".join(
        f"""
        <div class="card">
          <h3>Request #{request["id"]}</h3>
          <p>Status: {request.get("request_status", "submitted")}</p>
          <p class="muted">Requested by {request.get("requester_name") or "Portal User"} on {request.get("requested_at")}</p>
        </div>
        """
        for request in access_requests[:3]
    ) or '<div class="card"><h3>No access requests yet</h3><p>Access-request history will appear here once users start asking for access.</p></div>'

    redirect_note = ""
    if result.get("redirect_url"):
        redirect_note = f'<p><a class="button" href="{result["redirect_url"]}" target="_blank" rel="noreferrer">Continue</a></p>'
    contact_note = ""
    if result.get("contact_email"):
        contact_note = f'<p><strong>Contact:</strong> <a href="mailto:{result["contact_email"]}">{result["contact_email"]}</a></p>'

    body = f"""
    <section class="panel" style="margin-bottom: 24px;">
      <h1>{result.get("action", "Action")} for {agent["name"]}</h1>
      <p>{result.get("message")}</p>
      {contact_note}
      {redirect_note}
      <div class="actions">
        <a class="button secondary" href="/agents/{agent['id']}">Back to AI App</a>
        <a class="button secondary" href="/catalog">Back to Catalog</a>
      </div>
    </section>

    <section class="panel">
      <h2>Access Guidance</h2>
      <p>When an AI app requires manual enablement or permissions, use the owner contact and request history below to follow up.</p>
      <div class="catalog-list">{access_html}</div>
    </section>
    """
    return _layout(f"{result.get('action', 'Action')} {agent['name']}", body)


def render_agent_form_page(
    *,
    title: str,
    submit_label: str,
    taxonomy: dict[str, Any],
    values: dict[str, Any] | None = None,
    error: str | None = None,
    success: str | None = None,
    form_action: str = "/submit-agent",
) -> str:
    values = values or {}

    def value(name: str, default: str = "") -> str:
        raw = values.get(name, default)
        if raw is None:
            return ""
        if isinstance(raw, list):
            return ", ".join(str(item) for item in raw)
        return str(raw)

    def select_options(items: list[Any], current: str) -> str:
        rendered = []
        for item in items:
            if isinstance(item, dict):
                item_value = item["name"]
            else:
                item_value = str(item)
            selected = "selected" if item_value == current else ""
            rendered.append(f'<option value="{item_value}" {selected}>{item_value}</option>')
        return "".join(rendered)

    banner = ""
    if error:
        banner = f'<div class="banner" style="background:#fff3f0;border-color:#f3cbc2;color:#9b2d1f;">{error}</div>'
    elif success:
        banner = f'<div class="banner">{success}</div>'

    body = f"""
    <section class="panel">
      <h1>{title}</h1>
      <p>Capture the full internal AI app metadata set directly in the portal. This form supports the MVP manual entry workflow described in the PRD.</p>
      {banner}
      <form method="post" action="{form_action}">
        <div class="form-grid">
          <div class="field">
            <label for="name">AI App Name</label>
            <input id="name" name="name" value="{value("name")}" required />
          </div>
          <div class="field full">
            <label for="summary">Short Summary</label>
            <textarea id="summary" name="summary" required>{value("summary")}</textarea>
          </div>
          <div class="field full">
            <label for="description">Detailed Description</label>
            <textarea id="description" name="description">{value("description")}</textarea>
          </div>
          <div class="field select-field">
            <label for="category">Category</label>
            <select id="category" name="category" size="1" required>
              <option value="">Select category</option>
              {select_options(taxonomy.get("categories", []), value("category"))}
            </select>
          </div>
          <div class="field select-field">
            <label for="business_function">Business Function</label>
            <select id="business_function" name="business_function" size="1" required>
              <option value="">Select business function</option>
              {select_options(taxonomy.get("business_functions", []), value("business_function"))}
            </select>
          </div>
          <div class="field">
            <label for="owner_name">Owner Name</label>
            <input id="owner_name" name="owner_name" value="{value("owner_name")}" required />
          </div>
          <div class="field">
            <label for="owner_email">Owner Email</label>
            <input id="owner_email" name="owner_email" value="{value("owner_email")}" />
          </div>
          <div class="field">
            <label for="owner_team">Owner Team</label>
            <input id="owner_team" name="owner_team" value="{value("owner_team")}" required />
          </div>
          <div class="field">
            <label for="technical_owner_name">Technical Owner Name</label>
            <input id="technical_owner_name" name="technical_owner_name" value="{value("technical_owner_name")}" />
          </div>
          <div class="field">
            <label for="technical_owner_email">Technical Owner Email</label>
            <input id="technical_owner_email" name="technical_owner_email" value="{value("technical_owner_email")}" />
          </div>
          <div class="field select-field">
            <label for="status">Lifecycle Status</label>
            <select id="status" name="status" size="1" required>
              {select_options(taxonomy["controlled_values"]["status"], value("status", "draft"))}
            </select>
          </div>
          <div class="field select-field">
            <label for="approval_status">Approval Status</label>
            <select id="approval_status" name="approval_status" size="1" required>
              {select_options(taxonomy["controlled_values"]["approval_status"], value("approval_status", "not_submitted"))}
            </select>
          </div>
          <div class="field select-field">
            <label for="metadata_source">Metadata Source</label>
            <select id="metadata_source" name="metadata_source" size="1" required>
              {select_options(taxonomy["controlled_values"]["metadata_source"], value("metadata_source", "manual"))}
            </select>
          </div>
          <div class="field select-field">
            <label for="environment">Environment</label>
            <select id="environment" name="environment" size="1" required>
              {select_options(taxonomy["controlled_values"]["environment"], value("environment", "dev"))}
            </select>
          </div>
          <div class="field select-field">
            <label for="model_provider">Model Provider</label>
            <select id="model_provider" name="model_provider" size="1">
              <option value="">Select provider</option>
              {select_options(taxonomy.get("model_providers", []), value("model_provider"))}
            </select>
          </div>
          <div class="field select-field">
            <label for="data_classification">Data Classification</label>
            <select id="data_classification" name="data_classification" size="1">
              <option value="">Select classification</option>
              {select_options(taxonomy.get("data_classifications", []), value("data_classification"))}
            </select>
          </div>
          <div class="field full">
            <label for="tags">Tags</label>
            <input id="tags" name="tags" value="{value("tags")}" placeholder="Comma-separated tags" />
          </div>
          <div class="field full">
            <label for="supported_inputs">Supported Inputs</label>
            <textarea id="supported_inputs" name="supported_inputs">{value("supported_inputs")}</textarea>
          </div>
          <div class="field full">
            <label for="expected_outputs">Expected Outputs</label>
            <textarea id="expected_outputs" name="expected_outputs">{value("expected_outputs")}</textarea>
          </div>
          <div class="field full">
            <label for="tool_dependencies">Tool or System Dependencies</label>
            <textarea id="tool_dependencies" name="tool_dependencies">{value("tool_dependencies")}</textarea>
          </div>
          <div class="field full">
            <label for="authentication_requirements">Authentication / Access Requirements</label>
            <textarea id="authentication_requirements" name="authentication_requirements">{value("authentication_requirements")}</textarea>
          </div>
          <div class="field">
            <label for="launch_url">Launch URL</label>
            <input id="launch_url" name="launch_url" value="{value("launch_url")}" />
          </div>
          <div class="field">
            <label for="documentation_url">Documentation URL</label>
            <input id="documentation_url" name="documentation_url" value="{value("documentation_url")}" />
          </div>
          <div class="field">
            <label for="repository_url">Repository URL</label>
            <input id="repository_url" name="repository_url" value="{value("repository_url")}" />
          </div>
          <div class="field select-field">
            <label for="primary_action">Primary Action</label>
            <select id="primary_action" name="primary_action" size="1" required>
              {select_options(taxonomy["controlled_values"]["primary_action"], value("primary_action", "Launch"))}
            </select>
          </div>
          <div class="field full">
            <label for="limitations">Known Limitations</label>
            <textarea id="limitations" name="limitations">{value("limitations")}</textarea>
          </div>
        </div>
        <div class="actions">
          <button type="submit">{submit_label}</button>
          <a class="button secondary" href="/catalog">Cancel</a>
        </div>
      </form>
    </section>
    """
    return _layout(title, body)


def render_agent_detail_page(
    *,
    agent: dict[str, Any],
    reviews: list[dict[str, Any]] | None = None,
    analytics: dict[str, Any] | None = None,
    audit_events: list[dict[str, Any]] | None = None,
    access_requests: list[dict[str, Any]] | None = None,
) -> str:
    def maybe(value: Any, fallback: str = "Not provided") -> str:
        return str(value) if value not in (None, "", []) else fallback

    chips = "".join(
        f'<span class="chip">{chip}</span>'
        for chip in [
            agent.get("category") or "Uncategorized",
            agent.get("business_function") or "Unassigned function",
            agent.get("environment") or "dev",
            agent.get("status") or "draft",
            agent.get("approval_status") or "not_submitted",
            agent.get("metadata_source") or "manual",
        ]
    )
    tags = "".join(f'<span class="chip">{tag}</span>' for tag in (agent.get("tags") or []))
    reviews = reviews or []
    analytics = analytics or {}
    audit_events = audit_events or []
    access_requests = access_requests or []
    review_history = "".join(
        f"""
        <div class="card">
          <h3>{review["decision"].title()}</h3>
          <p>{review.get("comment") or "No comment provided."}</p>
          <p class="muted">By {review.get("reviewer_name") or "Portal Reviewer"} on {review.get("created_at")}</p>
        </div>
        """
        for review in reviews[:3]
    ) or '<div class="card"><h3>No review decisions yet</h3><p>This listing has not been approved or rejected yet.</p></div>'
    audit_history = "".join(
        f"""
        <div class="card">
          <h3>{event["event_name"]}</h3>
          <p>{event.get("actor_name") or "System"}</p>
          <p class="muted">{event.get("created_at")}</p>
        </div>
        """
        for event in audit_events[:4]
    ) or '<div class="card"><h3>No audit events yet</h3><p>Audit events will appear as this listing moves through create, review, and publish workflows.</p></div>'
    request_history = "".join(
        f"""
        <div class="card">
          <h3>Request #{request["id"]}</h3>
          <p>Status: {request.get("request_status", "submitted")}</p>
          <p class="muted">{request.get("requester_name") or "Portal User"} on {request.get("requested_at")}</p>
        </div>
        """
        for request in access_requests[:3]
    ) or '<div class="card"><h3>No access requests yet</h3><p>Request activity will appear here when the primary action requires access enablement.</p></div>'

    action_label = agent.get("primary_action") or "Launch"

    body = f"""
    <section class="hero">
      <div>
        <p class="muted">AI App Detail</p>
        <h1>{agent["name"]}</h1>
        <p>{agent["summary"]}</p>
        <div class="chips">{chips}</div>
        <div class="searchbar" style="margin-top: 20px;">
          <a class="button" href="/agents/{agent['id']}/action">{action_label}</a>
          <a class="button secondary" href="/agents/{agent['id']}/edit">Edit Metadata</a>
          <a class="button secondary" href="/agents/{agent['id']}/review">Review Workflow</a>
          <a class="button secondary" href="{agent.get("documentation_url") or "/docs"}">View Docs</a>
          <a class="button secondary" href="/catalog">Back to Catalog</a>
        </div>
      </div>
      <div class="panel">
        <h3>Readiness Snapshot</h3>
        <div class="metrics">
          <div class="metric">
            <strong>Approval</strong>
            <p>{maybe(agent.get("approval_status"))}</p>
          </div>
          <div class="metric">
            <strong>Environment</strong>
            <p>{maybe(agent.get("environment"))}</p>
          </div>
          <div class="metric">
            <strong>Owner Team</strong>
            <p>{maybe(agent.get("owner_team"))}</p>
          </div>
          <div class="metric">
            <strong>Metadata Source</strong>
            <p>{maybe(agent.get("metadata_source"))}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <div class="grid">
        <div class="card">
          <h3>Overview</h3>
          <p>{maybe(agent.get("description"), agent["summary"])}</p>
        </div>
        <div class="card">
          <h3>Inputs</h3>
          <p>{maybe(agent.get("supported_inputs"))}</p>
        </div>
        <div class="card">
          <h3>Outputs</h3>
          <p>{maybe(agent.get("expected_outputs"))}</p>
        </div>
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <div class="grid">
        <div class="card">
          <h3>Ownership</h3>
          <p><strong>Business Owner:</strong> {maybe(agent.get("owner_name"))}</p>
          <p><strong>Technical Owner:</strong> {maybe(agent.get("technical_owner_name"))}</p>
          <p><strong>Team:</strong> {maybe(agent.get("owner_team"))}</p>
        </div>
        <div class="card">
          <h3>Data Handling</h3>
          <p><strong>Classification:</strong> {maybe(agent.get("data_classification"))}</p>
          <p><strong>Auth Requirements:</strong> {maybe(agent.get("authentication_requirements"))}</p>
          <p><strong>Model Provider:</strong> {maybe(agent.get("model_provider"))}</p>
        </div>
        <div class="card">
          <h3>Technical Details</h3>
          <p><strong>Dependencies:</strong> {maybe(agent.get("tool_dependencies"))}</p>
          <p><strong>Repository:</strong> {maybe(agent.get("repository_url"))}</p>
          <p><strong>Documentation:</strong> {maybe(agent.get("documentation_url"))}</p>
        </div>
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <div class="grid">
        <div class="card">
          <h3>Known Limitations</h3>
          <p>{maybe(agent.get("limitations"), "No explicit limitations have been documented yet.")}</p>
        </div>
        <div class="card">
          <h3>Metadata</h3>
          <p><strong>Created:</strong> {maybe(agent.get("created_at"))}</p>
          <p><strong>Updated:</strong> {maybe(agent.get("updated_at"))}</p>
          <p><strong>Last Reviewed:</strong> {maybe(agent.get("last_reviewed_at"))}</p>
        </div>
        <div class="card">
          <h3>Tags</h3>
          <div class="chips">{tags or '<span class="muted">No tags assigned</span>'}</div>
        </div>
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Usage Analytics</h2>
      <div class="metrics">
        <div class="metric"><strong>Views</strong><p>{analytics.get("views", 0)}</p></div>
        <div class="metric"><strong>Launches</strong><p>{analytics.get("launches", 0)}</p></div>
        <div class="metric"><strong>Access Requests</strong><p>{analytics.get("access_requests", 0)}</p></div>
        <div class="metric"><strong>Contact Owner</strong><p>{analytics.get("contact_owner", 0)}</p></div>
        <div class="metric"><strong>View Demo</strong><p>{analytics.get("view_demo", 0)}</p></div>
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Review History</h2>
      <div class="catalog-list">
        {review_history}
      </div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Access Requests</h2>
      <div class="catalog-list">{request_history}</div>
    </section>

    <section class="panel" style="margin-bottom: 24px;">
      <h2>Audit Trail</h2>
      <div class="catalog-list">{audit_history}</div>
    </section>

    <section class="panel">
      <h2>Related AI Apps</h2>
      <p>Related AI app recommendations will build on category and business-function matching in a later story. For now, return to the catalog to explore similar AI apps.</p>
      <a class="button secondary" href="/catalog?category={agent.get("category") or ""}">Browse Similar AI Apps</a>
    </section>
    """
    return _layout(agent["name"], body)
