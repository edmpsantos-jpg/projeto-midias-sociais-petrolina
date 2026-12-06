# Analise de Dados de Midias Sociais para Apoio a Atuacao Ministerial (MPGO)

Curso: Tecnologia em Big Data e Inteligencia Artificial - PUC Goias (Projeto Integrador V-B)
Discente: Edmilton Pereira dos Santos
Professor Orientador: Thalles Bruno Goncalves Nery dos Santos
Organizacao Parceira: Promotoria de Justica da Comarca de Petrolina de Goias

## 1. Visao Geral e Finalidade
Solucao de Big Data (Python, Apache Hadoop HDFS, Apache Hive 4.0.0 e Streamlit) para coleta, integracao e analise tematica de noticias do portal oficial do MPGO (mpgo.mp.br/portal/noticias) e publicacoes do Instagram institucional (@mpgo_oficial). Amostra nao probabilistica por acessibilidade (N = 90: 60 noticias e 30 posts). Em conformidade com a LGPD, datasets brutos e tratados nao sao publicados neste repositorio.

## 2. Estrutura do Repositorio
- Coleta manual: portal institucional e Instagram. Dados coletados mantidos em ambiente privado.
- tratamento/: pipeline ETL e notebook (etl_mpgo.py, PI_VB_06_07_ETL.ipynb).
- documentacao/: dicionarios de estrutura dos dados (dicionario_dados_*.csv).
- infraestrutura/: configuracao Docker Compose (namenode, datanode, hive), DDLs e consultas HiveQL (hive/criar_tabelas.hql, hive/validar.hql, hive/consultas_analiticas.hql) e scripts de carga, validacao e exportacao (scripts/).
- dashboard/: aplicacao Streamlit de 3 paginas (app.py). Dockerfile.dashboard e iniciar_dashboard.ps1 ficam na raiz.

## 3. Como Reproduzir o Pipeline Completo
1. Camada Curada: Posicione publicacoes_hive.tsv (gerado pelo ETL) em infraestrutura/dados/.
2. Cluster Hadoop/Hive:
   cd infraestrutura
   docker compose up -d
3. Carga no HDFS e Validacao da Tabela Externa (mpgo.publicacoes):
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\carregar.ps1
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\validar.ps1
4. Execucao das Consultas HiveQL (Q01-Q09) e Exportacao UTF-8 para o Dashboard:
   Execute o script abaixo para rodar as nove consultas analiticas no HiveServer2 e exportar os arquivos .tsv limpos (sem BOM) para infraestrutura/evidencias/resultados_hive/:
   powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\exportar_resultados.ps1
5. Inicializacao do Dashboard Streamlit:
   Na raiz do projeto, execute o script abaixo (constroi a imagem pi-vb-dashboard:latest na primeira execucao e abre http://localhost:8501):
   cd ..
   powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar_dashboard.ps1

## 4. ETL e limitacoes de reproducao
Consulte tratamento/README_ETL.md para executar o ETL. A reproducao integral depende das bases privadas de entrada, nao distribuidas neste repositorio. O dashboard utiliza resultados exportados do Hive e TSV tratado local.