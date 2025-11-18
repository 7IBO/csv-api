"""Utilitaires et fonctions auxiliaires"""

import os
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, List, Dict, Any
import logging
import re
from functools import lru_cache

logger = logging.getLogger(__name__)


def generate_sample_csv(output_path: str, num_rows: int = 100000) -> None:
    """
    Génère un fichier CSV d'exemple avec données aléatoires.

    Args:
        output_path: Chemin du fichier à créer
        num_rows: Nombre de lignes à générer
    """
    logger.info(f"Génération du CSV: {output_path}")
    logger.info(f"Nombre de lignes: {num_rows:,}")

    categories = ["Electronics", "Clothing", "Books", "Home", "Sports", "Beauty"]
    regions = ["North", "South", "East", "West", "Central"]

    chunk_size = 50000
    output_path = Path(output_path)

    try:
        for chunk_num in range(0, num_rows, chunk_size):
            rows_in_chunk = min(chunk_size, num_rows - chunk_num)

            data = {
                'id': range(chunk_num, chunk_num + rows_in_chunk),
                'name': [f'Product_{i}' for i in range(chunk_num, chunk_num + rows_in_chunk)],
                'category': np.random.choice(categories, rows_in_chunk),
                'price': np.random.uniform(10, 1000, rows_in_chunk).round(2),
                'stock': np.random.randint(0, 10000, rows_in_chunk),
                'region': np.random.choice(regions, rows_in_chunk),
                'rating': np.random.uniform(1, 5, rows_in_chunk).round(1),
            }

            df = pd.DataFrame(data)
            mode = 'w' if chunk_num == 0 else 'a'
            header = chunk_num == 0

            df.to_csv(output_path, mode=mode, header=header, index=False)

            progress = min(chunk_num + rows_in_chunk, num_rows)
            percentage = (progress / num_rows) * 100
            logger.debug(f"Progression: {progress:,}/{num_rows:,} ({percentage:.1f}%)")

        logger.info(f"✓ CSV généré avec succès")

    except Exception as e:
        logger.error(f"✗ Erreur: {e}")
        if output_path.exists():
            output_path.unlink()
        raise


def get_csv_info(file_path: str) -> Tuple[int, List[str], float]:
    """
    Obtient les informations du fichier CSV (nombre de lignes, colonnes, taille).

    Args:
        file_path: Chemin du fichier CSV

    Returns:
        Tuple: (nombre_de_lignes, liste_colonnes, taille_mb)

    Raises:
        FileNotFoundError: Si le fichier n'existe pas
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Le fichier {file_path} n'existe pas")

    # Lire la première ligne pour obtenir les colonnes
    try:
        df_sample = pd.read_csv(file_path, nrows=1)
        columns = df_sample.columns.tolist()
    except Exception as e:
        logger.error(f"Erreur lors de la lecture du CSV: {e}")
        raise ValueError(f"Impossible de lire le fichier CSV: {e}")

    # Compter les lignes
    try:
        num_rows = sum(1 for _ in open(file_path)) - 1  # -1 pour le header
    except Exception as e:
        logger.warning(f"Erreur lors du comptage des lignes: {e}")
        num_rows = 0

    # Taille du fichier
    size_mb = path.stat().st_size / (1024 * 1024)

    return num_rows, columns, size_mb


def get_data_with_filters(
    file_path: str,
    filters: Dict[str, str] = None,
    offset: int = 0,
    limit: int = 50,
    chunk_size: int = 10000,
    filter_mode: str = "exact"
) -> Tuple[List[Dict[str, Any]], int, int]:
    """
    Fonction unifiée pour extraire les données avec pagination ET filtrage.

    Gère:
    - Pagination simple (offset/limit sans filtres)
    - Filtrage avec pagination (offset/limit appliqués aux résultats filtrés)
    - Deux modes de filtrage: "exact" et "contains"

    Args:
        file_path: Chemin du fichier CSV
        filters: Dict avec {colonne: valeur, ...} pour filtrer. None ou {} pour pas de filtres
        offset: Index de départ dans les résultats
        limit: Nombre de lignes à retourner
        chunk_size: Taille des chunks pour la lecture
        filter_mode: "exact" pour égalité stricte, "contains" pour recherche partielle

    Returns:
        Tuple: (lignes, total_matches, total_rows)
        - lignes: Les lignes retournées
        - total_matches: Nombre total de lignes correspondant aux filtres (ou au total sans filtres)
        - total_rows: Nombre total de lignes dans le fichier

    Raises:
        FileNotFoundError: Si le fichier n'existe pas
        ValueError: Si les paramètres sont invalides
    """
    if not Path(file_path).exists():
        raise FileNotFoundError(f"Le fichier {file_path} n'existe pas")

    if offset < 0 or limit < 0:
        raise ValueError("offset et limit doivent être >= 0")

    if limit == 0:
        limit = 50

    if filter_mode not in ["exact", "contains"]:
        raise ValueError(f"Mode de filtrage invalide: {filter_mode}. Doit être 'exact' ou 'contains'")

    # Normaliser les filtres
    if filters is None:
        filters = {}

    rows = []
    current_row = 0
    total_rows = 0
    total_matches = 0

    try:
        for chunk in pd.read_csv(file_path, chunksize=chunk_size):
            total_rows += len(chunk)

            # Appliquer les filtres si présents
            if filters:
                # Vérifier que toutes les colonnes existent
                missing_cols = [col for col in filters.keys() if col not in chunk.columns]
                if missing_cols:
                    raise ValueError(
                        f"Colonnes non trouvées: {missing_cols}. "
                        f"Colonnes disponibles: {chunk.columns.tolist()}"
                    )

                # Appliquer tous les filtres avec AND
                filtered_chunk = chunk.copy()

                for column, value in filters.items():
                    if filter_mode == "exact":
                        # Filtrage par égalité exacte
                        filtered_chunk = filtered_chunk[
                            filtered_chunk[column].astype(str) == str(value)
                        ]
                    elif filter_mode == "contains":
                        # Filtrage par contenance (gère les délimiteurs)
                        # Vectorisé avec str.contains pour performance
                        search_value = value.lower().strip()
                        mask = filtered_chunk[column].astype(str).str.lower().str.contains(
                            search_value,
                            na=False,
                            regex=False
                        )
                        filtered_chunk = filtered_chunk[mask]
            else:
                filtered_chunk = chunk

            # Compter les matches
            chunk_matches = len(filtered_chunk)
            chunk_start = current_row
            chunk_end = current_row + chunk_matches

            total_matches += chunk_matches

            # Vérifier si ce chunk contient la plage demandée (offset/limit)
            if chunk_end > offset:
                local_start = max(0, offset - chunk_start)
                local_end = min(len(filtered_chunk), offset + limit - chunk_start)

                subset = filtered_chunk.iloc[local_start:local_end]
                rows.extend(subset.to_dict('records'))

                if len(rows) >= limit:
                    rows = rows[:limit]
                    break

            current_row = chunk_end

        return rows, total_matches, total_rows

    except ValueError as e:
        raise e
    except Exception as e:
        logger.error(f"Erreur lors de la requête: {e}")
        raise ValueError(f"Erreur lors de la requête: {e}")


def get_rows_with_offset(
    file_path: str,
    offset: int,
    limit: int,
    chunk_size: int = 10000
) -> Tuple[List[Dict[str, Any]], int]:
    """
    Extrait les lignes avec pagination simple (sans filtres).

    Fonction wrapper pour compatibilité rétroactive.

    Args:
        file_path: Chemin du fichier CSV
        offset: Index de départ
        limit: Nombre de lignes à retourner
        chunk_size: Taille des chunks pour la lecture

    Returns:
        Tuple: (lignes, total_rows)

    Raises:
        FileNotFoundError: Si le fichier n'existe pas
        ValueError: Si les paramètres sont invalides
    """
    rows, _, total_rows = get_data_with_filters(
        file_path,
        filters=None,
        offset=offset,
        limit=limit,
        chunk_size=chunk_size
    )
    return rows, total_rows


@lru_cache(maxsize=1024)
def _compile_delimiter_pattern() -> re.Pattern:
    """
    Compile un regex pattern pour les délimiteurs.
    Résultat mis en cache pour performance.
    """
    return re.compile(r'[|>;,&\-]')


def _contains_value(cell_value: str, search_value: str) -> bool:
    """
    Vérifie si une valeur est contenue dans une cellule.
    Gère les délimiteurs courants: |, >, ;, &, -, ,

    Version optimisée avec regex compilé et split efficace.

    Args:
        cell_value: Contenu de la cellule (peut contenir plusieurs valeurs)
        search_value: Valeur à chercher

    Returns:
        True si search_value est trouvée dans cell_value
    """
    # Convertir en minuscules pour la comparaison insensible à la casse
    cell_str = str(cell_value).lower().strip()
    search_str = search_value.lower().strip()

    # Quick check: si la chaîne entière contient la recherche
    if search_str in cell_str:
        return True

    # Split par tous les délimiteurs en une seule opération regex
    parts = _compile_delimiter_pattern().split(cell_str)

    # Vérifier si la valeur exacte est dans une des parties
    # Utiliser any() avec générateur pour short-circuit (performance)
    return any(part.strip() == search_str for part in parts)


def query_csv(
    file_path: str,
    filters: Dict[str, str],
    limit: int = 50,
    chunk_size: int = 10000,
    filter_mode: str = "exact"
) -> Tuple[List[Dict[str, Any]], int, int]:
    """
    Filtre le CSV par une ou plusieurs colonnes avec opérateur AND.

    Args:
        file_path: Chemin du fichier CSV
        filters: Dict avec {colonne: valeur, ...}
                 Exemple: {"category": "Electronics"} ou {"category": "Electronics", "region": "North"}
        limit: Nombre max de résultats
        chunk_size: Taille des chunks
        filter_mode: Mode de filtrage - "exact" pour égalité stricte, "contains" pour recherche partielle

    Returns:
        Tuple: (résultats, total_matches, total_rows)

    Raises:
        FileNotFoundError: Si le fichier n'existe pas
        ValueError: Si une colonne n'existe pas ou aucun filtre fourni
    """
    if not Path(file_path).exists():
        raise FileNotFoundError(f"Le fichier {file_path} n'existe pas")

    if not filters:
        raise ValueError("Au moins un filtre doit être fourni")

    if limit <= 0:
        limit = 50

    if filter_mode not in ["exact", "contains"]:
        raise ValueError(f"Mode de filtrage invalide: {filter_mode}. Doit être 'exact' ou 'contains'")

    filtered_rows = []
    total_matches = 0
    total_rows = 0

    try:
        for chunk in pd.read_csv(file_path, chunksize=chunk_size):
            total_rows += len(chunk)

            # Vérifier que toutes les colonnes existent
            missing_cols = [col for col in filters.keys() if col not in chunk.columns]
            if missing_cols:
                raise ValueError(
                    f"Colonnes non trouvées: {missing_cols}. "
                    f"Colonnes disponibles: {chunk.columns.tolist()}"
                )

            # Appliquer tous les filtres avec AND
            filtered_chunk = chunk.copy()

            for column, value in filters.items():
                if filter_mode == "exact":
                    # Filtrage par égalité exacte
                    filtered_chunk = filtered_chunk[
                        filtered_chunk[column].astype(str) == str(value)
                    ]
                elif filter_mode == "contains":
                    # Filtrage par contenance (gère les délimiteurs)
                    # Vectorisé avec str.contains pour performance
                    search_value = value.lower().strip()
                    mask = filtered_chunk[column].astype(str).str.lower().str.contains(
                        search_value,
                        na=False,
                        regex=False
                    )
                    filtered_chunk = filtered_chunk[mask]

            total_matches += len(filtered_chunk)

            # Ajouter au résultat
            filtered_rows.extend(filtered_chunk.to_dict('records'))

            # Arrêter si assez de résultats
            if len(filtered_rows) >= limit:
                filtered_rows = filtered_rows[:limit]
                break

        return filtered_rows, total_matches, total_rows

    except ValueError as e:
        raise e
    except Exception as e:
        logger.error(f"Erreur lors de la requête: {e}")
        raise ValueError(f"Erreur lors de la requête: {e}")