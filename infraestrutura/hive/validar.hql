USE mpgo;
SET fs.defaultFS;
SET hive.execution.engine;
DESCRIBE FORMATTED publicacoes;
SELECT fonte, COUNT(*) AS quantidade FROM publicacoes GROUP BY fonte ORDER BY fonte;
SELECT COUNT(*) AS total, COUNT(DISTINCT id_publicacao) AS ids_unicos FROM publicacoes;
SELECT SUM(curtidas) AS curtidas, COUNT(curtidas) AS com_curtidas, COUNT(comentarios) AS com_comentarios FROM publicacoes WHERE fonte='instagram';
SELECT COUNT(data_publicacao) AS datas_exibidas, COUNT(data_publicacao_estimada) AS datas_estimadas FROM publicacoes;
SELECT assert_true(COUNT(*)=90 AND COUNT(DISTINCT id_publicacao)=90 AND SUM(CASE WHEN fonte='instagram' THEN 1 ELSE 0 END)=30 AND SUM(CASE WHEN fonte='portal' THEN 1 ELSE 0 END)=60 AND SUM(curtidas)=3625 AND COUNT(curtidas)=30 AND COUNT(comentarios)=0) FROM publicacoes;
