#!/bin/bash
# init-git.sh - Script para inicializar el repositorio Git

echo "🏀 Inicializando BasketStats Pro para GitHub..."
echo ""

# Verificar si git ya está inicializado
if [ -d .git ]; then
    echo "⚠️  Git ya está inicializado"
    read -p "¿Quieres continuar? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "📦 Inicializando git..."
    git init
fi

echo ""
echo "📋 Agregando todos los archivos..."
git add .

echo ""
echo "💾 Creando commit inicial..."
git commit -m "Initial commit: BasketStats Pro v2.0

- Autenticación con Supabase Auth
- Extracción inteligente de PDFs con Gemini
- Smart fuzzy matching de jugadores
- Staging area mejorado
- Dashboards de análisis completos
- Documentación profesional
- CI/CD con GitHub Actions"

echo ""
echo "🔄 Renombrando rama a 'main'..."
git branch -M main

echo ""
echo "✅ LISTO!"
echo ""
echo "📝 Próximos pasos:"
echo "   1. Crear repositorio en GitHub: https://github.com/new"
echo "   2. Ejecutar estos comandos:"
echo ""
echo "   git remote add origin https://github.com/TU_USUARIO/basketstats-pro.git"
echo "   git push -u origin main"
echo ""
echo "   3. Crear rama develop:"
echo "   git checkout -b develop"
echo "   git push -u origin develop"
echo ""
echo "4. En GitHub Settings:"
echo "   - Branch protection para 'main' y 'develop'"
echo "   - Requerir PR reviews"
echo "   - Habilitar Discussions"
echo ""
