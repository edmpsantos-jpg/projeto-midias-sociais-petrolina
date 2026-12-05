USE mpgo;

-- Q01: Evolucao mensal por fonte (apenas datas exibidas confirmadas; exclui 27 estimadas)
SELECT fonte, substr(cast(data_publicacao AS string), 1, 7) AS mes, count(*) AS n
FROM publicacoes
WHERE data_publicacao IS NOT NULL
GROUP BY fonte, substr(cast(data_publicacao AS string), 1, 7)
ORDER BY fonte, mes;

-- Q02: Distribuicao tematica por canal no recorte proposto (01/11 a 05/12/2026; datas exibidas)
SELECT fonte, tema, count(*) AS n
FROM publicacoes
WHERE data_publicacao BETWEEN '2026-11-01' AND '2026-12-05'
GROUP BY fonte, tema
ORDER BY fonte, n DESC, tema;

-- Q03: Curtidas medias e medianas por tema (Instagram)
SELECT tema, count(*) AS n, sum(curtidas) AS total_curtidas,
       round(avg(curtidas), 2) AS media_curtidas,
       round(percentile_approx(curtidas, 0.5), 2) AS mediana_curtidas
FROM publicacoes
WHERE fonte = 'instagram' AND curtidas IS NOT NULL
GROUP BY tema
ORDER BY media_curtidas DESC;

-- Q04: Curtidas medias e medianas por formato (Instagram)
SELECT formato, count(*) AS n, sum(curtidas) AS total_curtidas,
       round(avg(curtidas), 2) AS media_curtidas,
       round(percentile_approx(curtidas, 0.5), 2) AS mediana_curtidas
FROM publicacoes
WHERE fonte = 'instagram' AND curtidas IS NOT NULL
GROUP BY formato
ORDER BY media_curtidas DESC;

-- Q05: Referencias locais diretas por tema
SELECT fonte, tema, count(*) AS n
FROM publicacoes
WHERE referencia_local = true
GROUP BY fonte, tema
ORDER BY n DESC;

-- Q06: Cobertura de metricas e estatisticas globais (Instagram)
SELECT count(*) AS total_posts,
       count(curtidas) AS com_curtidas,
       count(comentarios) AS com_total_comentarios,
       count(comentarios_minimo) AS com_comentarios_visiveis,
       sum(curtidas) AS total_curtidas,
       round(avg(curtidas), 2) AS media_geral,
       round(percentile_approx(curtidas, 0.5), 2) AS mediana_geral
FROM publicacoes
WHERE fonte = 'instagram';

-- Q07: Instrumentos de atuacao por tema (Portal)
SELECT instrumento, tema, count(*) AS n
FROM publicacoes
WHERE fonte = 'portal'
GROUP BY instrumento, tema
ORDER BY n DESC, instrumento, tema;

-- Q08: Municipios principais mencionados (Portal)
SELECT municipio, count(*) AS n
FROM publicacoes
WHERE fonte = 'portal' AND municipio IS NOT NULL
GROUP BY municipio
ORDER BY n DESC, municipio;

-- Q09 (Complementar): Distribuicao tematica na amostra completa (90 registros, sem filtro de data)
SELECT fonte, tema, count(*) AS n
FROM publicacoes
GROUP BY fonte, tema
ORDER BY fonte, n DESC, tema;
