from pathlib import Path
import sqlite3

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS cost_standards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period TEXT NOT NULL,
    category TEXT NOT NULL,
    standard_qty REAL NOT NULL,
    standard_unit_cost REAL NOT NULL,
    UNIQUE(period, category)
);

CREATE TABLE IF NOT EXISTS actual_costs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    standard_id INTEGER NOT NULL,
    entry_date TEXT NOT NULL,
    actual_qty REAL NOT NULL,
    actual_unit_cost REAL NOT NULL,
    import_key TEXT UNIQUE,
    FOREIGN KEY (standard_id) REFERENCES cost_standards(id)
);
"""

_INITIALIZED_DBS: set[str] = set()


def _connect(db_path: str | Path = "variance.db") -> sqlite3.Connection:
    resolved_key: str | None = None
    if str(db_path) != ":memory:":
        path = Path(db_path).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        resolved_key = str(path)
        conn = sqlite3.connect(path)
    else:
        conn = sqlite3.connect(":memory:")

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")

    if resolved_key is None or resolved_key not in _INITIALIZED_DBS:
        conn.executescript(_SCHEMA_SQL)
        conn.commit()
        if resolved_key is not None:
            _INITIALIZED_DBS.add(resolved_key)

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