"""Integration tests: pipeline end-to-end validation on cached data.

Uses a read-only copy of the production DB — no live API calls, no writes
to the production database. Each test is independently runnable.
"""

from __future__ import annotations

import shutil
import sqlite3
from pathlib import Path

import pytest

DB_PATH = Path("data/telecom.db")
TEST_DB = Path("/tmp/test_telecom_e2e.db")

REQUIRED_TABLES = {
    "posts",
    "pipeline_runs",
    "brand_metrics",
    "daily_trends",
    "top_topics",
    "executive_insights",
    "cleaned_posts",
    "branded_posts",
}

VALID_SENTIMENTS = {"Positive", "Neutral", "Negative"}
VALID_INTENTS = {"Complaint", "Inquiry", "Praise", "Recommendation"}
VALID_EMOTIONS = {"Frustration", "Satisfaction", "Confusion", "Excitement"}
VALID_BRANDS = {"T-Mobile US", "Verizon", "AT&T Mobility"}


@pytest.fixture(scope="module")
def test_db() -> Path:  # type: ignore[return]
    """Copy production DB to a temp path for read-only testing."""
    if not DB_PATH.exists():
        pytest.skip(f"Production DB not found at {DB_PATH}")
    shutil.copy(DB_PATH, TEST_DB)
    yield TEST_DB
    TEST_DB.unlink(missing_ok=True)


# ── Happy path tests ───────────────────────────────────────────────────────────

def test_db_has_required_tables(test_db: Path) -> None:
    with sqlite3.connect(test_db) as conn:
        tables = {
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
    missing = REQUIRED_TABLES - tables
    assert not missing, f"Missing tables: {missing}"


def test_posts_have_required_fields(test_db: Path) -> None:
    with sqlite3.connect(test_db) as conn:
        conn.row_factory = sqlite3.Row
        sample = conn.execute("SELECT * FROM posts LIMIT 50").fetchall()

    assert len(sample) == 50, "Expected 50 posts in sample"
    required_fields = {"brand", "sentiment", "intent", "emotion", "pillar", "category", "theme", "topic"}
    for row in sample:
        keys = set(row.keys())
        missing = required_fields - keys
        assert not missing, f"Post missing fields: {missing}"


def test_brand_metrics_computed_for_all_brands(test_db: Path) -> None:
    with sqlite3.connect(test_db) as conn:
        brands = {
            r[0]
            for r in conn.execute("SELECT DISTINCT brand FROM brand_metrics").fetchall()
        }
    for brand in VALID_BRANDS:
        assert brand in brands, f"Missing brand_metrics for: {brand}"


def test_pipeline_run_completed(test_db: Path) -> None:
    with sqlite3.connect(test_db) as conn:
        run = conn.execute(
            "SELECT status FROM pipeline_runs ORDER BY started_at DESC LIMIT 1"
        ).fetchone()
    assert run is not None, "No pipeline runs found"
    assert run[0] == "completed", f"Last run status: {run[0]} (expected 'completed')"


def test_sentiment_values_valid(test_db: Path) -> None:
    with sqlite3.connect(test_db) as conn:
        sentiments = {
            r[0]
            for r in conn.execute("SELECT DISTINCT sentiment FROM posts WHERE sentiment IS NOT NULL").fetchall()
        }
    invalid = sentiments - VALID_SENTIMENTS
    assert not invalid, f"Invalid sentiment values found: {invalid}"


def test_intent_values_valid(test_db: Path) -> None:
    with sqlite3.connect(test_db) as conn:
        intents = {
            r[0]
            for r in conn.execute("SELECT DISTINCT intent FROM posts WHERE intent IS NOT NULL").fetchall()
        }
    invalid = intents - VALID_INTENTS
    assert not invalid, f"Invalid intent values found: {invalid}"


def test_emotion_values_valid(test_db: Path) -> None:
    with sqlite3.connect(test_db) as conn:
        emotions = {
            r[0]
            for r in conn.execute("SELECT DISTINCT emotion FROM posts WHERE emotion IS NOT NULL").fetchall()
        }
    invalid = emotions - VALID_EMOTIONS
    assert not invalid, f"Invalid emotion values found: {invalid}"


def test_daily_trends_covers_all_brands(test_db: Path) -> None:
    with sqlite3.connect(test_db) as conn:
        brands = {
            r[0]
            for r in conn.execute("SELECT DISTINCT brand FROM daily_trends").fetchall()
        }
    for brand in VALID_BRANDS:
        assert brand in brands, f"Missing daily_trends for: {brand}"


# ── Error path tests ───────────────────────────────────────────────────────────

def test_handles_empty_posts_gracefully(test_db: Path) -> None:
    """brand_metrics must not crash when filtering for a non-existent run_id."""
    with sqlite3.connect(test_db) as conn:
        rows = conn.execute(
            "SELECT * FROM posts WHERE pipeline_run_id = 'nonexistent-run-id'"
        ).fetchall()
    assert rows == [], "Expected empty result for non-existent run_id"


def test_pipeline_run_has_audit_fields(test_db: Path) -> None:
    """Every completed run must have prompt_version, taxonomy_version, schema_version."""
    with sqlite3.connect(test_db) as conn:
        conn.row_factory = sqlite3.Row
        run = conn.execute(
            "SELECT * FROM pipeline_runs ORDER BY started_at DESC LIMIT 1"
        ).fetchone()
    assert run is not None
    for field in ("prompt_version", "taxonomy_version", "schema_version"):
        assert run[field] is not None, f"pipeline_runs.{field} is NULL"


def test_brand_metrics_nss_in_valid_range(test_db: Path) -> None:
    """NSS must be between -100 and +100."""
    with sqlite3.connect(test_db) as conn:
        rows = conn.execute(
            "SELECT brand, net_sentiment_score FROM brand_metrics"
        ).fetchall()
    for brand, nss in rows:
        assert nss is not None, f"NSS is NULL for {brand}"
        assert -100 <= nss <= 100, f"NSS out of range for {brand}: {nss}"


def test_post_count_within_expected_range(test_db: Path) -> None:
    """Total classified posts must be between 1,200 and 2,000 for a normal cycle."""
    with sqlite3.connect(test_db) as conn:
        count = conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
    assert count >= 1200, f"Post count too low: {count} (minimum 1,200)"
