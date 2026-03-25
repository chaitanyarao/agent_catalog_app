import os
from pathlib import Path

import psycopg
from databricks.sdk import WorkspaceClient


SCHEMA_SQL_PATH = Path(__file__).with_name("schema.sql")


class DatabaseConnectionError(RuntimeError):
    """Raised when the app is missing the information required to connect."""


def database_config_snapshot() -> dict[str, str | bool]:
    return {
        "app_env": os.getenv("APP_ENV", "dev"),
        "schema": os.getenv("APP_DB_SCHEMA", "agent_catalog"),
        "lakebase_endpoint": os.getenv("LAKEBASE_ENDPOINT", os.getenv("ENDPOINT_NAME", "Not configured")),
        "has_connection_string": bool(os.getenv("LAKEBASE_DSN")),
        "has_pg_env": all(os.getenv(name) for name in ("PGHOST", "PGDATABASE", "PGUSER")),
        "has_password": bool(os.getenv("PGPASSWORD")),
    }


def _runtime_password() -> str:
    if os.getenv("PGPASSWORD"):
        return os.environ["PGPASSWORD"]

    endpoint_name = os.getenv("ENDPOINT_NAME") or os.getenv("LAKEBASE_ENDPOINT")
    if not endpoint_name:
        raise DatabaseConnectionError(
            "Database connection details are incomplete. Missing Lakebase endpoint for OAuth credential generation."
        )

    workspace = WorkspaceClient()
    credential = workspace.postgres.generate_database_credential(endpoint=endpoint_name)
    return credential.token


def _connection_kwargs() -> dict[str, str | int]:
    if os.getenv("LAKEBASE_DSN"):
        return {"conninfo": os.environ["LAKEBASE_DSN"]}

    required = {
        "host": os.getenv("PGHOST"),
        "dbname": os.getenv("PGDATABASE"),
        "user": os.getenv("PGUSER"),
    }
    missing = [name for name, value in required.items() if not value]
    if missing:
        raise DatabaseConnectionError(
            "Database connection details are not configured. Set LAKEBASE_DSN or "
            "the PGHOST, PGDATABASE, and PGUSER environment variables."
        )

    return {
        **required,
        "password": _runtime_password(),
        "port": int(os.getenv("PGPORT", "5432")),
        "sslmode": os.getenv("PGSSLMODE", "require"),
    }


def get_connection() -> psycopg.Connection:
    return psycopg.connect(**_connection_kwargs())


def test_connection() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()


def initialize_schema() -> None:
    sql = SCHEMA_SQL_PATH.read_text(encoding="utf-8")
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
