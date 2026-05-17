from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager

DB_URL = os.getenv("DATABASE_URL", "sqlite:///priorauth.db")


def _is_postgres_url(url: str) -> bool:
    return url.startswith("postgres://") or url.startswith("postgresql://")


def _sqlite_path(url: str) -> str:
    if url.startswith("sqlite:///"):
        return url.replace("sqlite:///", "", 1)
    return "priorauth.db"


def _normalize_postgres_dsn(url: str) -> str:
    if url.startswith("postgres://"):
        return "postgresql://" + url[len("postgres://") :]
    return url


@contextmanager
def get_conn():
    if _is_postgres_url(DB_URL):
        try:
            import psycopg
        except Exception as exc:  # pragma: no cover
            raise RuntimeError(
                "DATABASE_URL is PostgreSQL but psycopg is not installed. Install psycopg[binary]."
            ) from exc

        dsn = _normalize_postgres_dsn(DB_URL)
        with psycopg.connect(dsn) as conn:
            yield conn
            conn.commit()
        return

    conn = sqlite3.connect(_sqlite_path(DB_URL))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    if _is_postgres_url(DB_URL):
        with get_conn() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS submissions (
                submission_id UUID PRIMARY KEY,
                case_id TEXT NOT NULL,
                patient_id TEXT NOT NULL,
                payer_id TEXT NOT NULL,
                drug_class TEXT NOT NULL,
                status TEXT NOT NULL,
                approved BOOLEAN,
                reason TEXT,
                idempotency_key TEXT UNIQUE,
                created_at TIMESTAMPTZ DEFAULT now()
            )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS audit_events (
                event_id BIGSERIAL PRIMARY KEY,
                event_type TEXT NOT NULL,
                entity_id TEXT,
                payload JSONB,
                created_at TIMESTAMPTZ DEFAULT now()
            )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS retention_policies (
                policy_name TEXT PRIMARY KEY,
                table_name TEXT NOT NULL,
                retention_days INTEGER NOT NULL,
                archive_enabled BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMPTZ DEFAULT now()
            )"""
            )
        return

    with get_conn() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS submissions (
            submission_id TEXT PRIMARY KEY,
            case_id TEXT NOT NULL,
            patient_id TEXT NOT NULL,
            payer_id TEXT NOT NULL,
            drug_class TEXT NOT NULL,
            status TEXT NOT NULL,
            approved INTEGER,
            reason TEXT,
            idempotency_key TEXT UNIQUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS audit_events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            entity_id TEXT,
            payload TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS retention_policies (
            policy_name TEXT PRIMARY KEY,
            table_name TEXT NOT NULL,
            retention_days INTEGER NOT NULL,
            archive_enabled INTEGER NOT NULL DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )"""
        )


def init_delivery_tables() -> None:
    with get_conn() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS connector_delivery_attempts (
            attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            submission_id TEXT NOT NULL,
            connector TEXT NOT NULL,
            status TEXT NOT NULL,
            retry_count INTEGER NOT NULL DEFAULT 0,
            error_message TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )"""
        )
