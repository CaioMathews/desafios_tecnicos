BEGIN;

CREATE TEMP TABLE chamados (
    id INTEGER,
    status TEXT,
    prioridade TEXT,
    abertura DATE
);

INSERT INTO chamados (id, status, prioridade, abertura) VALUES
    (8, 'aberto', 'alta', DATE '2026-06-01'),
    (3, 'aberto', 'alta', DATE '2026-06-01'),
    (4, 'fechado', 'alta', DATE '2026-05-30'),
    (6, 'aberto', 'normal', DATE '2026-05-30'),
    (5, 'aberto', 'alta', DATE '2026-06-03'),
    (2, 'aberto', 'alta', DATE '2026-06-04');

SELECT
    id,
    abertura
FROM chamados
WHERE status = 'aberto'
    AND prioridade = 'alta'
ORDER BY
    abertura ASC,
    id ASC
LIMIT 3;

ROLLBACK;
