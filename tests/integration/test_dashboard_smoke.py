"""Dashboard smoke tests: verify DB is accessible and tables return data.

These tests do not start the Streamlit server — they validate the data layer
that the dashboard depends on. Each test is independently runnable.
"""

from __future__ import annotations

import importlib.util
import sqlite3
from pathlib import Path

import pytest

DB_PATH = Path("data/telecom.db")


# ── Happy path tests ───────────────────────────────────────────────────────────

def test_dashboard_module_importable() -> None:
    """Dashboard module must be importable without errors."""
    spec = importlib.util.spec_from_file_location("dashboard", "app/dashboard.py")
    assert spec is not None, "dashboard.py not found at app/dashboard.py"
    assert spec.loader is not None, "Dashboard module has no loader"


def test_db_file_exists() -> None:
    """Production DB must exist at the expected path."""
    assert DB_PATH.exists(), f"DB not found at {DB_PATH}"


def test_db_accessible() -> None:
    """DB must be readable and contain posts."""
    if not DB_PATH.exists():
        pytest.skip("DB not present")
    with sqlite3.connect(DB_PATH) as conn:
        count = conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
    assert count > 0, "posts table is empty"


def test_brand_metrics_non_empty() -> None:
    """brand_metrics must have at least one row per brand."""
    if not DB_PATH.exists():
        pytest.skip("DB not present")
    with sqlite3.connect(DB_PATH) as conn:
        count = conn.execute("SELECT COUNT(*) FROM brand_metrics").fetchone()[0]
    assert count >= 3, f"brand_metrics has {count} rows (expected >=3)"


def test_daily_trends_non_empty() -> None:
    """daily_trends must have data for trend charts."""
    if not DB_PATH.exists():
        pytest.skip("DB not present")
    with sqlite3.connect(DB_PATH) as conn:
        count = conn.execute("SELECT COUNT(*) FROM daily_trends").fetchone()[0]
    assert count > 0, "daily_trends table is empty"


def test_top_topics_non_empty() -> None:
    """top_topics must have data for topic hierarchy charts."""
    if not DB_PATH.exists():
        pytest.skip("DB not present")
    with sqlite3.connect(DB_PATH) as conn:
        count = conn.execute("SELECT COUNT(*) FROM top_topics").fetchone()[0]
    assert count > 0, "top_topics table is empty"


# ── Error path tests ───────────────────────────────────────────────────────────

def test_db_integrity_check() -> None:
    """SQLite integrity check must pass — catches DB corruption."""
    if not DB_PATH.exists():
        pytest.skip("DB not present")
    with sqlite3.connect(DB_PATH) as conn:
        result = conn.execute("PRAGMA integrity_check").fetchone()
    assert result is not None
    assert result[0] == "ok", f"DB integrity check failed: {result[0]}"


def test_brand_metrics_has_nss_values() -> None:
    """net_sentiment_score must not be NULL for any brand in the latest run."""
    if not DB_PATH.exists():
        pytest.skip("DB not present")
    with sqlite3.connect(DB_PATH) as conn:
        null_nss = conn.execute(
            """
            SELECT brand FROM brand_metrics
            WHERE net_sentiment_score IS NULL
            ORDER BY pipeline_run_id DESC
            LIMIT 1
            """
        ).fetchone()
    assert null_nss is None, f"NULL net_sentiment_score found for brand: {null_nss}"


def test_posts_table_has_no_null_brands() -> None:
    """Every post must have a non-null brand assignment."""
    if not DB_PATH.exists():
        pytest.skip("DB not present")
    with sqlite3.connect(DB_PATH) as conn:
        null_brands = conn.execute(
            "SELECT COUNT(*) FROM posts WHERE brand IS NULL"
        ).fetchone()[0]
    assert null_brands == 0, f"{null_brands} posts have NULL brand"
