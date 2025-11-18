"""Modèles Pydantic pour validation des requêtes et réponses"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class MetadataResponse(BaseModel):
    """Réponse pour l'endpoint métadonnées"""

    total_rows: int = Field(..., description="Nombre total de lignes")
    columns: List[str] = Field(..., description="Noms des colonnes")
    estimated_size_mb: float = Field(..., description="Taille estimée en MB")
    sample_row: Dict[str, Any] = Field(..., description="Exemple de première ligne")

    class Config:
        json_schema_extra = {
            "example": {
                "total_rows": 100000,
                "columns": ["id", "name", "category", "price"],
                "estimated_size_mb": 35.5,
                "sample_row": {"id": 1, "name": "Product", "category": "Electronics", "price": 99.99}
            }
        }


class DataRowsResponse(BaseModel):
    """Réponse pour l'endpoint pagination"""

    total_rows: int = Field(..., description="Nombre total de lignes dans le fichier")
    offset: int = Field(..., description="Offset appliqué")
    limit: int = Field(..., description="Limit appliquée")
    returned_rows: int = Field(..., description="Nombre de lignes retournées")
    rows: List[Dict[str, Any]] = Field(..., description="Les lignes")

    class Config:
        json_schema_extra = {
            "example": {
                "total_rows": 100000,
                "offset": 0,
                "limit": 10,
                "returned_rows": 10,
                "rows": [
                    {"id": 1, "name": "Product 1", "category": "Electronics"},
                    {"id": 2, "name": "Product 2", "category": "Books"}
                ]
            }
        }


class QueryResponse(BaseModel):
    """Réponse pour l'endpoint requête filtrée"""

    column: str = Field(..., description="Colonne filtrée")
    value: str = Field(..., description="Valeur recherchée")
    total_matches: int = Field(..., description="Nombre total de correspondances")
    returned_rows: int = Field(..., description="Nombre de lignes retournées")
    rows: List[Dict[str, Any]] = Field(..., description="Les résultats")

    class Config:
        json_schema_extra = {
            "example": {
                "column": "category",
                "value": "Electronics",
                "total_matches": 25000,
                "returned_rows": 10,
                "rows": [
                    {"id": 1, "name": "Laptop", "category": "Electronics", "price": 999.99}
                ]
            }
        }


class HealthResponse(BaseModel):
    """Réponse pour l'endpoint santé"""

    status: str = Field(..., description="Statut de l'API")
    csv_exists: bool = Field(..., description="Le fichier CSV existe-t-il?")
    csv_path: str = Field(..., description="Chemin du fichier CSV")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "csv_exists": True,
                "csv_path": "/data/data.csv"
            }
        }


class ErrorResponse(BaseModel):
    """Réponse d'erreur"""

    error: str = Field(..., description="Type d'erreur")
    message: str = Field(..., description="Message d'erreur")
    details: Optional[Dict[str, Any]] = Field(None, description="Détails supplémentaires")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "ValidationError",
                "message": "Paramètre invalide",
                "details": {"field": "offset", "value": -1}
            }
        }
