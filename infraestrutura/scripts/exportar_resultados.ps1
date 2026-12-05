Set-Location (Split-Path $PSScriptRoot -Parent)
New-Item -ItemType Directory -Force -Path ".\evidencias\resultados_hive" | Out-Null

$queries = @{
    "q01_evolucao_mensal"      = "USE mpgo; SELECT fonte, substr(cast(data_publicacao AS string), 1, 7) AS mes, count(*) AS n FROM publicacoes WHERE data_publicacao IS NOT NULL GROUP BY fonte, substr(cast(data_publicacao AS string), 1, 7) ORDER BY fonte, mes;"
    "q02_temas_recorte"        = "USE mpgo; SELECT fonte, tema, count(*) AS n FROM publicacoes WHERE data_publicacao BETWEEN '2026-11-01' AND '2026-12-05' GROUP BY fonte, tema ORDER BY fonte, n DESC, tema;"
    "q03_curtidas_tema"        = "USE mpgo; SELECT tema, count(*) AS n, sum(curtidas) AS total_curtidas, round(avg(curtidas), 2) AS media_curtidas, round(percentile_approx(curtidas, 0.5), 2) AS mediana_curtidas FROM publicacoes WHERE fonte = 'instagram' AND curtidas IS NOT NULL GROUP BY tema ORDER BY media_curtidas DESC;"
    "q04_curtidas_formato"     = "USE mpgo; SELECT formato, count(*) AS n, sum(curtidas) AS total_curtidas, round(avg(curtidas), 2) AS media_curtidas, round(percentile_approx(curtidas, 0.5), 2) AS mediana_curtidas FROM publicacoes WHERE fonte = 'instagram' AND curtidas IS NOT NULL GROUP BY formato ORDER BY media_curtidas DESC;"
    "q05_referencias_locais"   = "USE mpgo; SELECT fonte, tema, count(*) AS n FROM publicacoes WHERE referencia_local = true GROUP BY fonte, tema ORDER BY n DESC;"
    "q06_cobertura_metricas"   = "USE mpgo; SELECT count(*) AS total_posts, count(curtidas) AS com_curtidas, count(comentarios) AS com_total_comentarios, count(comentarios_minimo) AS com_comentarios_visiveis, sum(curtidas) AS total_curtidas, round(avg(curtidas), 2) AS media_geral, round(percentile_approx(curtidas, 0.5), 2) AS mediana_geral FROM publicacoes WHERE fonte = 'instagram';"
    "q07_instrumentos_portal"  = "USE mpgo; SELECT instrumento, tema, count(*) AS n FROM publicacoes WHERE fonte = 'portal' GROUP BY instrumento, tema ORDER BY n DESC, instrumento, tema;"
    "q08_municipios_portal"    = "USE mpgo; SELECT municipio, count(*) AS n FROM publicacoes WHERE fonte = 'portal' AND municipio IS NOT NULL GROUP BY municipio ORDER BY n DESC, municipio;"
    "q09_complementar_amostra" = "USE mpgo; SELECT fonte, tema, count(*) AS n FROM publicacoes GROUP BY fonte, tema ORDER BY fonte, n DESC, tema;"
}

foreach ($nome in ($queries.Keys | Sort-Object)) {
    $sql = $queries[$nome]
    $outFile = (Resolve-Path ".\evidencias\resultados_hive").Path + "\$nome.tsv"
    $rawLines = docker compose exec -T hive beeline -u "jdbc:hive2://localhost:10000/default" -n hive --silent=true --outputformat=tsv2 -e "$sql" 2>$null
    [System.IO.File]::WriteAllLines($outFile, $rawLines, [System.Text.UTF8Encoding]::new($false))
    Write-Host "Exportado: $nome.tsv" -ForegroundColor Green
}
