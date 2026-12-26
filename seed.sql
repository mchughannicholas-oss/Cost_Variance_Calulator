INSERT INTO cost_standards (period, category, standard_qty, standard_unit_cost)
VALUES ('2026-12', 'Materials', 100, 10);

INSERT INTO actual_costs (standard_id, entry_date, actual_qty, actual_unit_cost, import_key)
VALUES
    (1, '2026-12-05', 40, 9, 'seed-mat-1'),
    (1, '2026-12-18', 50, 12, 'seed-mat-2');