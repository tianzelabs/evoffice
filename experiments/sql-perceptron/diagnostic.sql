BEGIN;

CREATE TABLE IF NOT EXISTS diagnostic_example (
    id INTEGER PRIMARY KEY,
    x1 REAL NOT NULL,
    x2 REAL NOT NULL,
    label INTEGER NOT NULL CHECK (label IN (-1, 1)),
    UNIQUE (x1, x2)
);

INSERT INTO diagnostic_example (id, x1, x2, label) VALUES
    (1, -0.125, -2, -1), (2, 0.125, -2, 1),
    (3, -0.125,  2, -1), (4, 0.125,  2, 1),
    (5, -0.5, -1.5, -1), (6, 0.5, -1.5, 1),
    (7, -0.5,  1.5, -1), (8, 0.5,  1.5, 1)
ON CONFLICT (id) DO NOTHING;

CREATE VIEW IF NOT EXISTS diagnostic_prediction AS
WITH features AS (
    SELECT id, 'x1' AS feature_name, x1 AS value FROM diagnostic_example
    UNION ALL
    SELECT id, 'x2', x2 FROM diagnostic_example
), scores AS (
    SELECT c.neuron_id, f.id AS example_id,
           SUM(f.value * c.weight) + n.bias AS score
    FROM features AS f
    JOIN connection AS c ON c.feature_name = f.feature_name
    JOIN neuron AS n ON n.id = c.neuron_id
    GROUP BY c.neuron_id, f.id, n.bias
)
SELECT neuron_id, example_id, score,
       CASE WHEN score >= 0 THEN 1 ELSE -1 END AS prediction
FROM scores;

COMMIT;
