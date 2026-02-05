# init-git.ps1 - Script para inicializar el repositorio Git (PowerShell)

Write-Host "🏀 Inicializando BasketStats Pro para GitHub..." -ForegroundColor Cyan
Write-Host ""

# Verificar si git ya está inicializado
if (Test-Path .git) {
    Write-Host "⚠️  Git ya está inicializado" -ForegroundColor Yellow
    $response = Read-Host "¿Quieres continuar? (y/n)"
    if ($response -ne "y" -and $response -ne "Y") {
        exit 1
    }
} else {
    Write-Host "📦 Inicializando git..." -ForegroundColor Cyan
    git init
}

Write-Host ""
Write-Host "📋 Agregando todos los archivos..." -ForegroundColor Cyan
git add .

Write-Host ""
Write-Host "💾 Creando commit inicial..." -ForegroundColor Cyan
git commit -m "Initial commit: BasketStats Pro v2.0

- Autenticación con Supabase Auth
- Extracción inteligente de PDFs con Gemini
- Smart fuzzy matching de jugadores
- Staging area mejorado
- Dashboards de análisis completos
- Documentación profesional
- CI/CD con GitHub Actions"

Write-Host ""
Write-Host "🔄 Renombrando rama a 'main'..." -ForegroundColor Cyan
git branch -M main

Write-Host ""
Write-Host "✅ LISTO!" -ForegroundColor Green
Write-Host ""
Write-Host "📝 Próximos pasos:" -ForegroundColor Cyan
Write-Host "   1. Crear repositorio en GitHub: https://github.com/new"
Write-Host "   2. Ejecutar estos comandos:"
Write-Host ""
Write-Host "   git remote add origin https://github.com/TU_USUARIO/basketstats-pro.git" -ForegroundColor Yellow
Write-Host "   git push -u origin main" -ForegroundColor Yellow
Write-Host ""
Write-Host "   3. Crear rama develop:" -ForegroundColor Cyan
Write-Host "   git checkout -b develop" -ForegroundColor Yellow
Write-Host "   git push -u origin develop" -ForegroundColor Yellow
Write-Host ""
Write-Host "   4. En GitHub Settings:" -ForegroundColor Cyan
Write-Host "      - Branch protection para 'main' y 'develop'" -ForegroundColor Yellow
Write-Host "      - Requerir PR reviews" -ForegroundColor Yellow
Write-Host "      - Habilitar Discussions" -ForegroundColor Yellow
Write-Host ""
