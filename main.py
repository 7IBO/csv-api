#!/usr/bin/env python3
"""
API CSV - Application principale
Framework: FastAPI
Objectif: Traiter efficacement les fichiers CSV volumineux (1GB+)
"""

import os
import sys
from pathlib import Path

# Ajouter le répertoire courant au path
sys.path.insert(0, str(Path(__file__).parent))

from src.app import app
from src.config import settings
from src.utils import generate_sample_csv

import uvicorn
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Point d'entrée principal de l'application"""

    logger.info("=" * 70)
    logger.info("Démarrage de l'API CSV")
    logger.info("=" * 70)

    # Vérifier si le fichier CSV existe
    csv_path = Path(settings.CSV_FILE_PATH)

    if not csv_path.exists():
        logger.warning(f"Fichier CSV non trouvé: {csv_path}")
        logger.info("Génération d'un fichier CSV de test...")

        try:
            generate_sample_csv(
                output_path=str(csv_path),
                num_rows=100000  # 100k lignes pour le test (~ 35 MB)
            )
            logger.info(f"✓ Fichier CSV généré: {csv_path}")

            # Afficher les infos du fichier
            size_mb = csv_path.stat().st_size / (1024 * 1024)
            logger.info(f"  Taille: {size_mb:.2f} MB")

        except Exception as e:
            logger.error(f"✗ Erreur lors de la génération du CSV: {e}")
            sys.exit(1)
    else:
        size_mb = csv_path.stat().st_size / (1024 * 1024)
        logger.info(f"✓ Fichier CSV trouvé: {csv_path} ({size_mb:.2f} MB)")

    # Démarrer le serveur
    logger.info(f"Démarrage du serveur Uvicorn")
    logger.info(f"  Host: {settings.API_HOST}")
    logger.info(f"  Port: {settings.API_PORT}")
    logger.info(f"  Workers: {settings.WORKERS}")
    logger.info("")
    logger.info("Documentation disponible sur:")
    logger.info(f"  Swagger: http://{settings.API_HOST}:{settings.API_PORT}/docs")
    logger.info(f"  ReDoc: http://{settings.API_HOST}:{settings.API_PORT}/redoc")
    logger.info("=" * 70)
    logger.info("")

    # Utiliser une string d'import pour que workers fonctionne correctement
    uvicorn.run(
        "src.app:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        workers=settings.WORKERS,
        log_level=settings.LOG_LEVEL.lower(),
        access_log=True
    )


if __name__ == "__main__":
    main()