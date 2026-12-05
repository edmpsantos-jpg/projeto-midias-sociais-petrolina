Set-Location $PSScriptRoot
$img = docker images -q pi-vb-dashboard:latest
if (-not $img) {
    Write-Host "Construindo imagem local pi-vb-dashboard:latest (apenas na primeira execucao)..." -ForegroundColor Cyan
    docker build -t pi-vb-dashboard:latest -f .\Dockerfile.dashboard .
}
Write-Host "Iniciando Streamlit em http://localhost:8501 ..." -ForegroundColor Green
docker run --rm -it -p 127.0.0.1:8501:8501 -v "${PWD}:/app" pi-vb-dashboard:latest
