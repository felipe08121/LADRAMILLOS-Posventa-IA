$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$config = Join-Path $PSScriptRoot "config_demo.ps1"
if (-not (Test-Path $config)) {
    Write-Host "Falta config_demo.ps1. Copia config_demo.ejemplo.ps1, renómbralo y configura la URL." -ForegroundColor Yellow
    exit 1
}
. $config

$venvPadre = Join-Path (Split-Path $PSScriptRoot -Parent) ".venv\Scripts\python.exe"
$venvActual = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (Test-Path $venvPadre) { $python = $venvPadre }
elseif (Test-Path $venvActual) { $python = $venvActual }
else { $python = "python" }

Write-Host "Iniciando Chat Cliente Posventa en http://localhost:8502" -ForegroundColor Green
Write-Host "En otra terminal, n8n debe estar activo; OpenAI requiere acceso a Internet. Ollama es opcional." -ForegroundColor Cyan
& $python -m streamlit run (Join-Path $PSScriptRoot "chat_cliente.py") --server.port 8502 --server.address 127.0.0.1 --server.headless true
