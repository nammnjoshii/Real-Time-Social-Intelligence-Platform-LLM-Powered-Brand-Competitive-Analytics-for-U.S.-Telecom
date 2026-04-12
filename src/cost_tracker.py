"""Cost tracking for pipeline runs.

Records token usage per stage, computes run cost at current API pricing,
enforces a monthly budget cap, and generates per-run cost reports.

All writes go to the ``token_usage`` table in the SQLite database.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

# API pricing per million tokens (update if pricing changes)
_INPUT_COST_PER_MTK: float = 3.00
_OUTPUT_COST_PER_MTK: float = 15.00

_DEFAULT_DB_PATH = Path("data/telecom.db")
_DEFAULT_MONTHLY_CAP: float = 75.0
_BUDGET_ALERT_THRESHOLD: float = 0.80  # Alert at 80% of monthly cap


class BudgetExceededError(Exception):
    """Raised when the monthly API budget cap has been reached.

    Args:
        message: Human-readable description including current spend and cap.
    """


@dataclass(frozen=True)
class TokenUsage:
    """Immutable record of token usage for a single pipeline stage.

    Attributes:
        run_id: Identifier of the pipeline run.
        stage: Pipeline stage name (e.g. 'classify', 'insights').
        input_tokens: Number of input tokens consumed.
        output_tokens: Number of output tokens consumed.
        recorded_at: UTC timestamp of the record.
    """

    run_id: str
    stage: str
    input_tokens: int
    output_tokens: int
    recorded_at: datetime


@dataclass(frozen=True)
class CostReport:
    """Per-run cost summary.

    Attributes:
        run_id: Identifier of the pipeline run.
        total_input_tokens: Total input tokens across all stages.
        total_output_tokens: Total output tokens across all stages.
        total_cost_usd: Total cost in USD.
        cost_per_post_usd: Cost per classified post.
        by_stage: Per-stage breakdown of tokens and cost.
    """

    run_id: str
    total_input_tokens: int
    total_output_tokens: int
    total_cost_usd: float
    cost_per_post_usd: float
    by_stage: dict[str, dict[str, float | int]]


def record_token_usage(
    run_id: str,
    stage: str,
    input_tokens: int,
    output_tokens: int,
    db_path: Path = _DEFAULT_DB_PATH,
) -> None:
    """Log token usage for a pipeline stage to the database.

    Args:
        run_id: Identifier of the current pipeline run.
        stage: Name of the pipeline stage (e.g. 'classify', 'insights').
        input_tokens: Number of input tokens consumed in this stage.
        output_tokens: Number of output tokens consumed in this stage.
        db_path: Path to the SQLite database file.

    Raises:
        sqlite3.OperationalError: If the token_usage table does not exist.
    """
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO token_usage (run_id, stage, input_tokens, output_tokens, recorded_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (run_id, stage, input_tokens, output_tokens, datetime.utcnow().isoformat()),
        )


def compute_run_cost(run_id: str, db_path: Path = _DEFAULT_DB_PATH) -> float:
    """Calculate total API cost for a pipeline run in USD.

    Args:
        run_id: Identifier of the pipeline run.
        db_path: Path to the SQLite database file.

    Returns:
        Total cost in USD, rounded to 4 decimal places. Returns 0.0 if
        no token usage records exist for the given run_id.
    """
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            "SELECT SUM(input_tokens), SUM(output_tokens) FROM token_usage WHERE run_id = ?",
            (run_id,),
        ).fetchone()

    if not row or row[0] is None:
        return 0.0

    input_tokens: int = int(row[0])
    output_tokens: int = int(row[1])
    input_cost = (input_tokens / 1_000_000) * _INPUT_COST_PER_MTK
    output_cost = (output_tokens / 1_000_000) * _OUTPUT_COST_PER_MTK
    return float(round(input_cost + output_cost, 4))


def check_budget_gate(
    run_id: str,
    monthly_cap: float = _DEFAULT_MONTHLY_CAP,
    db_path: Path = _DEFAULT_DB_PATH,
) -> bool:
    """Check whether the current run is within the monthly budget cap.

    Emits a warning when monthly spend reaches 80% of the cap.
    Raises BudgetExceededError if the cap has been reached.

    Args:
        run_id: Identifier of the current pipeline run (unused in cost
            calculation but kept for logging context).
        monthly_cap: Maximum allowed monthly API spend in USD.
        db_path: Path to the SQLite database file.

    Returns:
        True if the budget is within limits.

    Raises:
        BudgetExceededError: If monthly spend has reached or exceeded the cap.
    """
    current_month = datetime.utcnow().strftime("%Y-%m")

    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            """
            SELECT SUM(input_tokens), SUM(output_tokens)
            FROM token_usage
            WHERE strftime('%Y-%m', recorded_at) = ?
            """,
            (current_month,),
        ).fetchone()

    if not row or row[0] is None:
        return True

    monthly_cost = (row[0] / 1_000_000 * _INPUT_COST_PER_MTK) + (
        row[1] / 1_000_000 * _OUTPUT_COST_PER_MTK
    )
    utilisation_pct = (monthly_cost / monthly_cap) * 100

    if monthly_cost >= monthly_cap * _BUDGET_ALERT_THRESHOLD:
        print(
            f"[COST WARNING] Monthly spend: ${monthly_cost:.2f} "
            f"({utilisation_pct:.0f}% of ${monthly_cap:.0f} cap)"
        )

    if monthly_cost >= monthly_cap:
        raise BudgetExceededError(
            f"Monthly API budget cap of ${monthly_cap:.2f} reached. "
            f"Current spend: ${monthly_cost:.2f}. "
            "Halt pipeline or request a cap increase before continuing."
        )

    return True


def generate_cost_report(
    run_id: str,
    db_path: Path = _DEFAULT_DB_PATH,
) -> CostReport:
    """Return a per-run cost summary.

    Args:
        run_id: Identifier of the pipeline run.
        db_path: Path to the SQLite database file.

    Returns:
        CostReport with total tokens, total cost, cost per post,
        and a per-stage breakdown.
    """
    with sqlite3.connect(db_path) as conn:
        stage_rows = conn.execute(
            """
            SELECT stage, SUM(input_tokens), SUM(output_tokens)
            FROM token_usage
            WHERE run_id = ?
            GROUP BY stage
            """,
            (run_id,),
        ).fetchall()

        post_count_row = conn.execute(
            "SELECT post_count FROM pipeline_runs WHERE run_id = ?",
            (run_id,),
        ).fetchone()

    total_input = sum(int(r[1]) for r in stage_rows)
    total_output = sum(int(r[2]) for r in stage_rows)
    total_cost = compute_run_cost(run_id, db_path)
    post_count = int(post_count_row[0]) if post_count_row and post_count_row[0] else 1

    by_stage: dict[str, dict[str, float | int]] = {
        r[0]: {
            "input_tokens": int(r[1]),
            "output_tokens": int(r[2]),
            "cost_usd": round(
                (int(r[1]) / 1_000_000 * _INPUT_COST_PER_MTK)
                + (int(r[2]) / 1_000_000 * _OUTPUT_COST_PER_MTK),
                4,
            ),
        }
        for r in stage_rows
    }

    return CostReport(
        run_id=run_id,
        total_input_tokens=total_input,
        total_output_tokens=total_output,
        total_cost_usd=total_cost,
        cost_per_post_usd=round(total_cost / post_count, 6),
        by_stage=by_stage,
    )
