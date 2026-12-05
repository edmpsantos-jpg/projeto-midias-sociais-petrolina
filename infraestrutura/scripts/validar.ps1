$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$jdbc = "jdbc:hive2://localhost:10000/default"
& docker compose exec -T hive beeline -u $jdbc -n hive -e "SELECT 1;"
if ($LASTEXITCODE -ne 0) { throw "HiveServer2 ainda nao disponivel; verificar logs." }
& docker compose exec -T hive beeline -u $jdbc -n hive -f /lab/hive/criar_tabelas.hql
if ($LASTEXITCODE -ne 0) { throw "DDL falhou" }
& docker compose exec -T hive beeline -u $jdbc -n hive --force=false -f /lab/hive/validar.hql | Tee-Object -FilePath evidencias/validacao_hive.txt
if ($LASTEXITCODE -ne 0) { throw "Validacao Hive falhou" }
& docker compose exec -T namenode hdfs dfsadmin -report | Out-File -Encoding utf8 evidencias/hdfs_report.txt
if ($LASTEXITCODE -ne 0) { throw "Relatorio HDFS falhou" }
& docker compose exec -T namenode hdfs fsck /mpgo/curated/publicacoes -files -blocks -locations | Out-File -Encoding utf8 evidencias/hdfs_fsck.txt
if ($LASTEXITCODE -ne 0) { throw "FSCK falhou" }
& docker compose ps | Out-File -Encoding utf8 evidencias/docker_ps.txt
if ($LASTEXITCODE -ne 0) { throw "Docker ps falhou" }
