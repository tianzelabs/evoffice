CREATE TABLE token (
    seq TEXT, pos INTEGER, symbol TEXT NOT NULL,
    PRIMARY KEY (seq, pos)
);
CREATE TABLE embedding (
    symbol TEXT, dim INTEGER, value REAL NOT NULL, PRIMARY KEY (symbol, dim)
);
CREATE TABLE position_embedding (
    pos INTEGER, dim INTEGER, value REAL NOT NULL, PRIMARY KEY (pos, dim)
);
CREATE TABLE projection (
    kind TEXT, src INTEGER, dst INTEGER, weight REAL NOT NULL,
    PRIMARY KEY (kind, src, dst)
);
CREATE TABLE output_weight (
    dim INTEGER, symbol TEXT, weight REAL NOT NULL, PRIMARY KEY (dim, symbol)
);
CREATE TABLE training_step (
    step INTEGER PRIMARY KEY, seq TEXT NOT NULL, pos INTEGER NOT NULL,
    target TEXT NOT NULL, rate REAL NOT NULL, loss_before REAL NOT NULL,
    FOREIGN KEY (seq, pos) REFERENCES token
);
CREATE TABLE output_update (
    step INTEGER REFERENCES training_step, dim INTEGER, symbol TEXT,
    before REAL NOT NULL, gradient REAL NOT NULL, after REAL NOT NULL,
    PRIMARY KEY (step, dim, symbol),
    FOREIGN KEY (dim, symbol) REFERENCES output_weight
);

INSERT INTO token VALUES
    ('base',0,'A'), ('base',1,'B'), ('base',2,'A'), ('base',3,'B'),
    ('changed',0,'A'), ('changed',1,'B'), ('changed',2,'B'), ('changed',3,'B');
INSERT INTO embedding VALUES ('A',0,1), ('A',1,0), ('B',0,0), ('B',1,1);
INSERT INTO position_embedding VALUES (0,0,0), (0,1,0), (1,0,0.25), (1,1,-0.25),
                                      (2,0,-0.25), (2,1,0.25);
INSERT INTO projection VALUES
    ('Q',0,0,1), ('Q',0,1,0), ('Q',1,0,0), ('Q',1,1,1),
    ('K',0,0,1), ('K',0,1,0), ('K',1,0,0), ('K',1,1,1),
    ('V',0,0,1), ('V',0,1,0.5), ('V',1,0,-0.5), ('V',1,1,1);
INSERT INTO output_weight VALUES (0,'A',0.5), (0,'B',-0.5), (1,'A',-0.25), (1,'B',0.25);

-- A token has a forward activation only when this fixture has its position vector.
CREATE VIEW input_activation AS
SELECT t.seq, t.pos, e.dim, e.value + p.value AS value
FROM token AS t
JOIN embedding AS e USING (symbol)
JOIN position_embedding AS p ON p.pos = t.pos AND p.dim = e.dim;

CREATE VIEW qkv AS
SELECT x.seq, x.pos, w.kind, w.dst AS dim, SUM(x.value * w.weight) AS value
FROM input_activation AS x JOIN projection AS w ON w.src = x.dim
GROUP BY x.seq, x.pos, w.kind, w.dst;

CREATE VIEW attention AS
WITH scores AS (
    SELECT q.seq, q.pos AS i, k.pos AS j, SUM(q.value * k.value) / sqrt(2.0) AS score
    FROM qkv AS q JOIN qkv AS k ON k.seq = q.seq AND k.dim = q.dim AND k.pos <= q.pos
    WHERE q.kind = 'Q' AND k.kind = 'K'
    GROUP BY q.seq, q.pos, k.pos
), shifts AS (
    SELECT *, MAX(score) OVER (PARTITION BY seq, i) AS peak FROM scores
), numerators AS (
    SELECT seq, i, j, exp(score - peak) AS numerator FROM shifts
)
SELECT seq, i, j, numerator / SUM(numerator) OVER (PARTITION BY seq, i) AS weight
FROM numerators;

CREATE VIEW context AS
SELECT a.seq, a.i AS pos, v.dim, SUM(a.weight * v.value) AS value
FROM attention AS a JOIN qkv AS v ON v.seq = a.seq AND v.pos = a.j AND v.kind = 'V'
GROUP BY a.seq, a.i, v.dim;

CREATE VIEW readout AS
WITH logits AS (
    SELECT c.seq, c.pos, w.symbol, SUM(c.value * w.weight) AS logit
    FROM context AS c JOIN output_weight AS w USING (dim)
    GROUP BY c.seq, c.pos, w.symbol
), shifts AS (
    SELECT *, MAX(logit) OVER (PARTITION BY seq, pos) AS peak FROM logits
), numerators AS (
    SELECT *, exp(logit - peak) AS numerator FROM shifts
)
SELECT seq, pos, symbol, logit,
       numerator / SUM(numerator) OVER (PARTITION BY seq, pos) AS probability
FROM numerators;

CREATE VIEW next_token_loss AS
SELECT r.seq, r.pos, r.symbol AS target, -ln(r.probability) AS loss
FROM readout AS r
JOIN token AS t ON t.seq = r.seq AND t.pos = r.pos + 1 AND t.symbol = r.symbol;
