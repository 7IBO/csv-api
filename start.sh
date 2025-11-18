#!/bin/bash

# Démarrage de l'API CSV (Linux/macOS)

set -e

echo ""
echo "========================================="
echo "   API CSV - Demarrage"
echo "========================================="
echo ""

# Vérifier Python
if ! command -v python3 &> /dev/null; then
    echo "ERREUR: Python3 n'est pas installe"
    echo "Installez Python depuis: https://www.python.org/downloads/"
    exit 1
fi

python3 --version

echo ""
echo "Verification des dependances..."

# Vérifier si les dépendances sont installées
if ! python3 -c "import fastapi, uvicorn, pandas, pydantic" 2>/dev/null; then
    echo "Installation des dependances..."
    python3 -m pip install --upgrade pip
    python3 -m pip install -r requirements.txt
fi

echo "OK Dependances ok"
echo ""
echo "Demarrage de l'API..."
echo ""
echo "Documentation: http://127.0.0.1:8000/docs"
echo ""

python3 main.py