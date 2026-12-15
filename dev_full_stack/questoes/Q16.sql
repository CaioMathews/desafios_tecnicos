BEGIN;

CREATE TEMP TABLE chamados (id INTEGER, status TEXT);
CREATE TEMP TABLE comentarios (chamado_id INTEGER);

INSERT INTO chamados (id, status) VALUES
    (4, 'aberto'), (5, 'aberto'), (6, 'fechado');
INSERT INTO comentarios (chamado_id) VALUES (4), (NULL);

SELECT chamados.id
FROM chamados
WHERE chamados.status = 'aberto'
    AND NOT EXISTS (
        SELECT 1
        FROM comentarios
        WHERE comentarios.chamado_id = chamados.id
    );

ROLLBACK;
