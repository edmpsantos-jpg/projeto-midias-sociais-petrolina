#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
jdbc=jdbc:hive2://localhost:10000/default
docker compose exec -T hive beeline -u "$jdbc" -n hive -e 'SELECT 1;'
docker compose exec -T hive beeline -u "$jdbc" -n hive -f /lab/hive/criar_tabelas.hql
docker compose exec -T hive beeline -u "$jdbc" -n hive --force=false -f /lab/hive/validar.hql | tee evidencias/validacao_hive.txt
docker compose exec -T namenode hdfs dfsadmin -report > evidencias/hdfs_report.txt
docker compose exec -T namenode hdfs fsck /mpgo/curated/publicacoes -files -blocks -locations > evidencias/hdfs_fsck.txt
docker compose ps > evidencias/docker_ps.txt
