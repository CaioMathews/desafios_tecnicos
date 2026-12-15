BEGIN;

CREATE TEMP TABLE apontamentos (protocolo INTEGER, minutos INTEGER);

INSERT INTO apontamentos (protocolo, minutos) VALUES
    (7, 35), (7, 25), (8, 60), (8, 20), (9, 59);

SELECT
    protocolo,
    SUM(minutos) AS total
FROM apontamentos
GROUP BY protocolo
HAVING SUM(minutos) >= 60
ORDER BY
    total DESC,
    protocolo ASC;

ROLLBACK;
