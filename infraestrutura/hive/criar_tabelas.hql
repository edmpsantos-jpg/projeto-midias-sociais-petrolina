CREATE DATABASE IF NOT EXISTS mpgo;
USE mpgo;
CREATE EXTERNAL TABLE IF NOT EXISTS publicacoes (
  id_publicacao STRING,
  fonte STRING,
  data_publicacao DATE,
  data_publicacao_estimada DATE,
  precisao_data STRING,
  hora_publicacao STRING,
  data_coleta DATE,
  titulo STRING,
  resumo STRING,
  url STRING,
  url_noticia STRING,
  categoria_original STRING,
  tema STRING,
  tema_secundario STRING,
  instrumento STRING,
  instrumento_original STRING,
  municipio STRING,
  municipios_mencionados STRING,
  referencia_local BOOLEAN,
  formato STRING,
  curtidas BIGINT,
  comentarios BIGINT,
  comentarios_minimo BIGINT,
  republicacoes BIGINT,
  total_interacoes BIGINT,
  aplicabilidade_local STRING,
  metodo_coleta STRING,
  evidencia STRING,
  status_recorte STRING
)
ROW FORMAT DELIMITED FIELDS TERMINATED BY '\t'
STORED AS TEXTFILE
LOCATION 'hdfs://namenode:8020/mpgo/curated/publicacoes'
TBLPROPERTIES ('serialization.null.format'='\\N');
