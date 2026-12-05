$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
function D {
    & docker @args
    if ($LASTEXITCODE -ne 0) { throw "Docker falhou: $args" }
}
if (!(Test-Path "dados/publicacoes_hive.tsv")) { throw "Copie o TSV para dados/" }
$linhas = @(Get-Content -Encoding UTF8 "dados/publicacoes_hive.tsv")
if ($linhas.Count -ne 90 -or @($linhas | Where-Object { ($_ -split "`t").Count -ne 29 }).Count -ne 0) { throw "TSV invalido: esperados 90 x 29" }
D compose exec -T namenode bash /lab/scripts/preparar_hdfs.sh
D compose cp dados/publicacoes_hive.tsv namenode:/tmp/publicacoes_hive.tsv
D compose exec -T namenode hdfs dfs -put -f /tmp/publicacoes_hive.tsv /mpgo/curated/publicacoes/publicacoes_hive.tsv
D compose exec -T namenode hdfs dfs -chmod 644 /mpgo/curated/publicacoes/publicacoes_hive.tsv
D compose exec -T namenode hdfs dfs -ls /mpgo/curated/publicacoes
D compose exec -T namenode hdfs fsck /mpgo/curated/publicacoes -files -blocks -locations
