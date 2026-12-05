# Projeto Integrador V-B — ETL
## Execução local
Python 3.9+; apenas biblioteca padrão para o ETL.
`python etl_mpgo.py --entrada /caminho/bases --saida /caminho/saida`
A entrada deve conter instagram_mpgo.csv e noticias_mpgo.csv (30 e 60 registros).
No Colab abra PI_VB_06_07_ETL.ipynb e execute em ordem; envie os dois CSVs quando solicitado.
O notebook não contém saídas nem datasets. A tabela de correspondências editoriais é uma lista de IDs revisável, não um classificador automático.

## HDFS e Hive (a executar após configurar o ambiente)
Use o arquivo publicacoes_hive.tsv sem cabeçalho, UTF-8, tabulações e nulos \N. CSV integrado não deve ser copiado ao mesmo diretório HDFS.
A partir de uma máquina com acesso ao HDFS, execute:
```
hdfs dfs -mkdir -p /mpgo/curated/publicacoes
hdfs dfs -put -f publicacoes_hive.tsv /mpgo/curated/publicacoes/
hdfs dfs -ls /mpgo/curated/publicacoes
```
No ambiente Hive, execute criar_tabelas.hql (por exemplo, hive -f criar_tabelas.hql, ou Beeline com URL JDBC configurada).
Validação inicial:
```
USE mpgo;
SELECT fonte, count(*) FROM publicacoes GROUP BY fonte;
SELECT count(*), count(DISTINCT id_publicacao) FROM publicacoes;
SELECT sum(curtidas), count(comentarios) FROM publicacoes WHERE fonte='instagram';
```
Esperados: 30 instagram, 60 portal, 90 registros e IDs distintos, 3625 curtidas, 0 totais de comentários disponíveis.
Não declare execução distribuída sem evidências. TSV é opção de transporte; Parquet poderá ser criado no Hive posteriormente.
## Privacidade
Não publicar datasets, HTML, capturas ou relatórios com conteúdo coletado no repositório. Revisar títulos/resumos e referências pessoais antes de uso externo. As fontes originais ficam em ambiente privado.
