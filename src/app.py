"""Application FastAPI principale"""

from fastapi import FastAPI, Query, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pathlib import Path
import logging

from src.config import settings
from src.models import MetadataResponse, DataRowsResponse, QueryResponse, HealthResponse, ErrorResponse
from src.utils import get_csv_info, get_rows_with_offset, query_csv, get_data_with_filters

logger = logging.getLogger(__name__)

# Créer l'application FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    description="API RESTful optimisée pour traiter les fichiers CSV volumineux",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "HEAD", "OPTIONS"],
    allow_headers=["*"],
)


# ============================================================================
# EXCEPTION HANDLERS
# ============================================================================

@app.exception_handler(FileNotFoundError)
async def file_not_found_handler(request, exc):
    """Gestion des fichiers manquants"""
    return JSONResponse(
        status_code=404,
        content={
            "error": "FileNotFoundError",
            "message": str(exc)
        }
    )


@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    """Gestion des erreurs de validation"""
    return JSONResponse(
        status_code=400,
        content={
            "error": "ValidationError",
            "message": str(exc)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Gestion des erreurs générales"""
    logger.error(f"Erreur non gérée: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "Une erreur interne s'est produite"
        }
    )


# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/", tags=["Root"])
async def root():
    """Endpoint racine - Bienvenue"""
    return {
        "message": "Bienvenue dans l'API CSV",
        "version": settings.APP_VERSION,
        "endpoints": {
            "health": "/health",
            "metadata": "/api/data/metadata",
            "data": "/api/data",
            "docs": "/docs"
        },
        "usage": {
            "pagination": "/api/data?offset=0&limit=50",
            "filter_single_column": "/api/data?category=Electronics&limit=50",
            "filter_multiple_columns": "/api/data?category=Electronics&region=North&limit=50",
            "filter_with_pagination": "/api/data?category=Electronics&offset=10&limit=50"
        }
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Vérification de la santé de l'API"""
    csv_exists = Path(settings.CSV_FILE_PATH).exists()

    return HealthResponse(
        status="healthy" if csv_exists else "warning",
        csv_exists=csv_exists,
        csv_path=str(Path(settings.CSV_FILE_PATH).absolute())
    )


@app.get("/api/data/metadata", response_model=MetadataResponse, tags=["Data"])
async def get_metadata():
    """
    Retourne les métadonnées du fichier CSV.

    Inclut:
    - Nombre total de lignes
    - Noms des colonnes
    - Taille estimée en MB
    - Exemple de première ligne
    """
    try:
        total_rows, columns, size_mb = get_csv_info(settings.CSV_FILE_PATH)

        # Obtenir l'exemple de première ligne
        try:
            import pandas as pd
            first_row = pd.read_csv(settings.CSV_FILE_PATH, nrows=1).iloc[0].to_dict()
        except Exception as e:
            logger.warning(f"Impossible de lire le premier ligne: {e}")
            first_row = {}

        return MetadataResponse(
            total_rows=total_rows,
            columns=columns,
            estimated_size_mb=round(size_mb, 2),
            sample_row=first_row
        )

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Erreur dans get_metadata: {e}")
        raise HTTPException(status_code=500, detail="Erreur serveur")


@app.get("/api/data", tags=["Data"])
async def get_data(
    request: Request,
    offset: int = Query(0, ge=0, le=1000000, description="Index de départ pour la pagination"),
    limit: int = Query(50, ge=1, le=1000, description="Nombre de lignes à retourner"),
    filter_mode: str = Query("exact", description="Mode de filtrage: 'exact' pour égalité stricte, 'contains' pour recherche partielle")
):
    """
    Obtient et filtre les données - Endpoint unifié pour pagination ET filtrage.

    MODES D'UTILISATION:

    1️⃣  PAGINATION (sans filtre):
        /api/data?offset=0&limit=50
        /api/data?offset=100&limit=25

    2️⃣  FILTRAGE EXACT (1 colonne):
        /api/data?category=Electronics&limit=50
        /api/data?region=North&limit=100

    3️⃣  FILTRAGE CONTIENT (recherche partielle):
        /api/data?categories=PUZZLE&filter_mode=contains&limit=50
        /api/data?region=North&filter_mode=contains&limit=100

    4️⃣  FILTRAGE MULTI-COLONNES (AND):
        /api/data?category=Electronics&region=North&limit=50
        /api/data?category=Books&region=South&stock=1000&limit=100

    5️⃣  FILTRAGE MULTI-COLONNES AVEC CONTIENT:
        /api/data?categories=PUZZLE&region=North&filter_mode=contains&limit=50

    6️⃣  FILTRAGE + PAGINATION:
        /api/data?category=Electronics&offset=10&limit=50
        /api/data?region=North&stock=5000&offset=0&limit=100

    Paramètres:
    - offset: Index de départ (défaut: 0) - ignoré si des filtres sont présents
    - limit: Nombre de résultats (défaut: 50, max: 1000)
    - filter_mode: Mode de filtrage (défaut: "exact")
      * "exact": égalité stricte (comparaison normale)
      * "contains": recherche partielle intelligente (gère les délimiteurs |, >, ;, &, -, ,)
    - Autres paramètres: Filtres (colonne=valeur)

    Logique:
    - Si AUCUN filtre (sauf offset/limit/filter_mode) → Pagination simple
    - Si DES FILTRES → Recherche filtrée avec AND
    - Les filtres multiples combinent avec AND (toutes les conditions doivent être vraies)
    - Pour "contains": gère les délimiteurs courants dans les champs multi-valeurs
    """
    try:
        # Valider le mode de filtrage
        if filter_mode not in ["exact", "contains"]:
            raise ValueError(f"filter_mode invalide: '{filter_mode}'. Doit être 'exact' ou 'contains'")

        # Récupérer tous les paramètres de query
        query_params = dict(request.query_params)

        # Extraire offset, limit et filter_mode des filtres
        query_params.pop('offset', None)
        query_params.pop('limit', None)
        query_params.pop('filter_mode', None)

        # Utiliser la fonction unifiée qui gère pagination et filtrage
        rows, total_matches, total_rows = get_data_with_filters(
            settings.CSV_FILE_PATH,
            filters=query_params if query_params else None,
            offset=offset,
            limit=limit,
            chunk_size=settings.CHUNK_SIZE,
            filter_mode=filter_mode
        )

        # MODE 1: Pas de filtres -> Pagination simple
        if not query_params:
            # Vérifier que l'offset n'est pas hors limites
            if offset >= total_rows and total_rows > 0:
                raise ValueError(
                    f"offset {offset} dépasse le nombre total de lignes ({total_rows})"
                )

            return DataRowsResponse(
                total_rows=total_rows,
                offset=offset,
                limit=limit,
                returned_rows=len(rows),
                rows=rows
            )

        # MODE 2: Avec filtres -> Recherche filtrée avec pagination
        else:
            return QueryResponse(
                column=", ".join(query_params.keys()),
                value=", ".join(query_params.values()),
                total_matches=total_matches,
                returned_rows=len(rows),
                rows=rows
            )

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Erreur dans get_data: {e}")
        raise HTTPException(status_code=500, detail="Erreur serveur")


# ============================================================================
# STARTUP/SHUTDOWN EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Exécuté au démarrage de l'application"""
    logger.info("Application démarrée")


@app.on_event("shutdown")
async def shutdown_event():
    """Exécuté à l'arrêt de l'application"""
    logger.info("Application arrêtée")