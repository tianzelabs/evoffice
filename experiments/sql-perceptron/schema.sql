BEGIN IMMEDIATE;

CREATE TABLE example (
    id INTEGER PRIMARY KEY,
    split TEXT NOT NULL CHECK (split IN ('train', 'holdout')),
    position INTEGER NOT NULL CHECK (position > 0),
    label INTEGER NOT NULL CHECK (label IN (-1, 1)),
    UNIQUE (split, position)
);

CREATE TABLE feature (
    name TEXT PRIMARY KEY NOT NULL
);

CREATE TABLE example_feature (
    example_id INTEGER NOT NULL REFERENCES example,
    feature_name TEXT NOT NULL REFERENCES feature,
    value INTEGER NOT NULL,
    PRIMARY KEY (example_id, feature_name)
);

CREATE TABLE neuron (
    id TEXT PRIMARY KEY NOT NULL,
    updates_enabled INTEGER NOT NULL CHECK (updates_enabled IN (0, 1)),
    bias INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE connection (
    neuron_id TEXT NOT NULL REFERENCES neuron,
    feature_name TEXT NOT NULL REFERENCES feature,
    weight INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (neuron_id, feature_name)
);

CREATE TABLE training_event (
    neuron_id TEXT NOT NULL REFERENCES neuron,
    example_id INTEGER NOT NULL REFERENCES example,
    score INTEGER NOT NULL,
    prediction INTEGER NOT NULL CHECK (prediction IN (-1, 1)),
    bias_before INTEGER NOT NULL,
    bias_delta INTEGER NOT NULL,
    PRIMARY KEY (neuron_id, example_id)
);

CREATE TABLE connection_event (
    neuron_id TEXT NOT NULL,
    example_id INTEGER NOT NULL,
    feature_name TEXT NOT NULL,
    weight_before INTEGER NOT NULL,
    weight_delta INTEGER NOT NULL,
    PRIMARY KEY (neuron_id, example_id, feature_name),
    FOREIGN KEY (neuron_id, example_id) REFERENCES training_event,
    FOREIGN KEY (neuron_id, feature_name) REFERENCES connection
);

CREATE VIEW prediction AS
WITH scores AS (
    SELECT c.neuron_id, f.example_id,
           SUM(f.value * c.weight) + n.bias AS score
    FROM example_feature AS f
    JOIN connection AS c ON c.feature_name = f.feature_name
    JOIN neuron AS n ON n.id = c.neuron_id
    GROUP BY c.neuron_id, f.example_id, n.bias
)
SELECT neuron_id, example_id, score,
       CASE WHEN score >= 0 THEN 1 ELSE -1 END AS label
FROM scores;

-- A zero bias_delta means the learner was correct or the updates were disabled.
-- Otherwise bias_delta is the target label, which also scales each feature.
CREATE TRIGGER apply_training_event AFTER INSERT ON training_event
BEGIN
    SELECT RAISE(ABORT, 'training event requires a training example')
    WHERE (SELECT split FROM example WHERE id = NEW.example_id) <> 'train';

    INSERT INTO connection_event
    SELECT NEW.neuron_id, NEW.example_id, c.feature_name,
           c.weight, NEW.bias_delta * f.value
    FROM connection AS c
    JOIN example_feature AS f ON f.feature_name = c.feature_name
    WHERE c.neuron_id = NEW.neuron_id AND f.example_id = NEW.example_id;

    UPDATE connection
    SET weight = weight + (
        SELECT weight_delta FROM connection_event AS t
        WHERE t.neuron_id = connection.neuron_id
          AND t.feature_name = connection.feature_name
          AND t.example_id = NEW.example_id
    )
    WHERE neuron_id = NEW.neuron_id;

    UPDATE neuron SET bias = bias + NEW.bias_delta WHERE id = NEW.neuron_id;
END;

-- EXP001 fixture. Position is order within a split, independent of row ID.
INSERT INTO example VALUES
    (1, 'train', 1, -1),   (2, 'train', 2, 1),
    (3, 'train', 3, -1),   (4, 'train', 4, 1),
    (5, 'holdout', 1, -1), (6, 'holdout', 2, 1),
    (7, 'holdout', 3, -1), (8, 'holdout', 4, 1);
INSERT INTO feature VALUES ('x1'), ('x2');
INSERT INTO example_feature VALUES
    (1, 'x1', -1), (1, 'x2', -1), (2, 'x1', 1), (2, 'x2', -1),
    (3, 'x1', -1), (3, 'x2',  1), (4, 'x1', 1), (4, 'x2',  1),
    (5, 'x1', -2), (5, 'x2', -2), (6, 'x1', 2), (6, 'x2', -2),
    (7, 'x1', -2), (7, 'x2',  2), (8, 'x1', 2), (8, 'x2',  2);
INSERT INTO neuron (id, updates_enabled) VALUES ('enabled', 1), ('frozen', 0);
INSERT INTO connection (neuron_id, feature_name)
SELECT neuron.id, feature.name FROM neuron CROSS JOIN feature;

PRAGMA application_id = 0x534B4954;
PRAGMA user_version = 1;
COMMIT;
