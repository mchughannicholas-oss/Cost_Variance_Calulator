from pathlib import Path
import sqlite3


def _connect(db_path: str | Path = "variance.db") -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def upsert_standard(
    period: str,
    category: str,
    standard_qty: float,
    standard_unit_cost: float,
    db_path: str | Path = "variance.db",
) -> int:
    clean_category = category.strip()
    sql = """
        INSERT INTO cost_standards (
            period,
            category,
            standard_qty,
            standard_unit_cost
        )
        VALUES (?, ?, ?, ?)
        ON CONFLICT(period, category) DO UPDATE SET
            standard_qty = excluded.standard_qty,
            standard_unit_cost = excluded.standard_unit_cost
    """
    with _connect(db_path) as conn:
        conn.execute(
            sql,
            (period.strip(), clean_category, standard_qty, standard_unit_cost),
        )
        row = conn.execute(
            "SELECT id FROM cost_standards WHERE period = ? AND category = ?",
            (period.strip(), clean_category),
        ).fetchone()
        return int(row["id"])


def fetch_variance_rows(
    period: str,
    db_path: str | Path = "variance.db",
) -> list[dict]:
    sql = """
        SELECT
            s.id AS standard_id,
            s.period,
            s.category,
            s.standard_qty,
            s.standard_unit_cost,
            (s.standard_qty * s.standard_unit_cost) AS standard_total,
            COALESCE(SUM(a.actual_qty * a.actual_unit_cost), 0) AS actual_total
        FROM cost_standards s
        LEFT JOIN actual_costs a ON a.standard_id = s.id
        WHERE s.period = ?
        GROUP BY
            s.id,
            s.period,
            s.category,
            s.standard_qty,
            s.standard_unit_cost
        ORDER BY s.category
    """
    with _connect(db_path) as conn:
        rows = conn.execute(sql, (period.strip(),)).fetchall()
        return [dict(row) for row in rows]