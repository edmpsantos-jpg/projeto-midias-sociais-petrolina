#!/bin/bash
set -euo pipefail
for i in $(seq 1 60); do
  report=$(hdfs dfsadmin -report 2>/dev/null || true)
  if echo "$report" | grep -Eq 'Live datanodes \([1-9][0-9]*\)' && hdfs dfsadmin -safemode get | grep -qi 'OFF'; then
    hdfs dfs -mkdir -p /tmp /user/hive/warehouse /user/hive/external /mpgo/curated/publicacoes
    hdfs dfs -chmod 1777 /tmp
    hdfs dfs -chown -R hive /user/hive /mpgo
    hdfs dfsadmin -report
    exit 0
  fi
  sleep 5
done
echo "HDFS nao ficou pronto; verificar logs." >&2
exit 1
