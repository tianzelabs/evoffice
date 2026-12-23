BEGIN IMMEDIATE;

INSERT INTO training_step
SELECT 1, seq, pos, target, 0.1, loss
FROM next_token_loss WHERE seq = 'base' AND pos = 1;

WITH gradients AS (
    SELECT s.step, w.dim, w.symbol, w.weight, s.rate,
           c.value * (r.probability - (w.symbol = s.target)) AS gradient
    FROM training_step AS s
    JOIN context AS c ON c.seq = s.seq AND c.pos = s.pos
    JOIN output_weight AS w ON w.dim = c.dim
    JOIN readout AS r ON r.seq = s.seq AND r.pos = s.pos AND r.symbol = w.symbol
    WHERE s.step = 1
)
INSERT INTO output_update
SELECT step, dim, symbol, weight, gradient, weight - rate * gradient FROM gradients;

UPDATE output_weight SET weight = (
    SELECT u.after FROM output_update AS u
    WHERE u.step = 1 AND u.dim = output_weight.dim AND u.symbol = output_weight.symbol
);

COMMIT;
