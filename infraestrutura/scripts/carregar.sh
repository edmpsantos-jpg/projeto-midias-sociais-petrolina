#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
test -f dados/publicacoes_hive.tsv
awk -F '\t' 'NF!=29{bad=1} END{exit (bad || NR!=90)}' dados/publicacoes_hive.tsv
docker compose exec -T namenode bash /lab/scripts/preparar_hdfs.sh
docker compose cp dados/publicacoes_hive.tsv namenode:/tmp/publicacoes_hive.tsv
docker compose exec -T namenode hdfs dfs -put -f /tmp/publicacoes_hive.tsv /mpgo/curated/publicacoes/publicacoes_hive.tsv
docker compose exec -T namenode hdfs dfs -chmod 644 /mpgo/curated/publicacoes/publicacoes_hive.tsv
docker compose exec -T namenode hdfs dfs -ls /mpgo/curated/publicacoes
docker compose exec -T namenode hdfs fsck /mpgo/curated/publicacoes -files -blocks -locations
