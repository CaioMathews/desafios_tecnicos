BEGIN;

CREATE TEMP TABLE equipes (id INTEGER);
CREATE TEMP TABLE chamados (equipe_id INTEGER, status TEXT);

INSERT INTO equipes (id) VALUES (1), (2), (3);
INSERT INTO chamados (equipe_id, status) VALUES
    (1, 'aberto'),
    (1, 'aberto'),
    (1, 'fechado'),
    (2, 'fechado');

SELECT
    equipes.id,
    COUNT(chamados.equipe_id) AS total
FROM equipes
LEFT JOIN chamados
    ON chamados.equipe_id = equipes.id
    AND chamados.status = 'aberto'
GROUP BY equipes.id
ORDER BY equipes.id;

ROLLBACK;
