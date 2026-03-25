from __future__ import annotations

from typing import Any

from psycopg.rows import dict_row

from db import get_connection


CONTROLLED_VALUES = {
    "status": ["draft", "review", "approved", "production", "deprecated", "retired"],
    "approval_status": ["not_submitted", "pending_review", "approved", "rejected"],
    "metadata_source": ["manual", "synced", "hybrid"],
    "environment": ["dev", "test", "prod"],
    "primary_action": ["Launch", "Request Access", "Contact Owner", "View Demo"],
}


def get_taxonomy_snapshot() -> dict[str, Any]:
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT name, description FROM agent_catalog.categories ORDER BY name ASC")
            categories = list(cur.fetchall())
            cur.execute("SELECT name, description FROM agent_catalog.business_functions ORDER BY name ASC")
            business_functions = list(cur.fetchall())
            cur.execute("SELECT name FROM agent_catalog.tags ORDER BY name ASC")
            tags = [row["name"] for row in cur.fetchall()]

    return {
        "internal_only": True,
        "controlled_values": CONTROLLED_VALUES,
        "categories": categories,
        "business_functions": business_functions,
        "tags": tags,
        "model_providers": [
            "Azure OpenAI",
            "OpenAI",
            "Databricks",
            "Anthropic",
            "Custom",
        ],
        "data_classifications": [
            "Public",
            "Internal",
            "Confidential",
            "Restricted",
        ],
    }
