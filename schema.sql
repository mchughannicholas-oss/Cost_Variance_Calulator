PRAGMA foreign_keys = ON;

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