# CSV API - API RESTful Optimisée pour Fichiers Volumineux

Une API FastAPI moderne et performante pour traiter efficacement des fichiers CSV volumineux (1 Go+) sans charger les données entièrement en mémoire.

## 🎯 Caractéristiques

- ✅ **Optimisation Mémoire** - Lecture par blocs (chunking) pour traiter des fichiers énormes
- ✅ **Performance** - Arrêt anticipé sur les requêtes filtrées
- ✅ **Pagination** - Navigation efficace dans les données
- ✅ **Production-Ready** - Gestion d'erreurs robuste et logging
- ✅ **Documentation** - Swagger UI et ReDoc intégrés
- ✅ **Multi-Plateforme** - Windows, macOS, Linux

## 📦 Structure du Projet

```
csv-api/
├── main.py                 # Point d'entrée
├── requirements.txt        # Dépendances
├── .env.example           # Configuration example
├── start.bat              # Démarrage Windows
├── start.sh               # Démarrage Unix
├── README.md              # Ce fichier
└── src/
    ├── __init__.py
    ├── app.py             # Application FastAPI
    ├── config.py          # Configuration
    ├── models.py          # Modèles Pydantic
    └── utils.py           # Fonctions utilitaires
```

## 🚀 Démarrage Rapide

### 1. Installer Python (si nécessaire)

Téléchargez Python 3.10+ depuis https://www.python.org

**Important**: Cochez "Add Python to PATH" pendant l'installation

### 2. Cloner le projet

```bash
git clone <repo> csv-api
cd csv-api
```

### 3. Démarrer l'API

**Windows:**
```bash
start.bat
```

**Linux/macOS:**
```bash
bash start.sh
```

### 4. Accédez à la documentation

Ouvrez votre navigateur: http://127.0.0.1:8000/docs

## 📡 API Endpoints

### GET `/api/data/metadata`
Retourne les métadonnées du fichier CSV.

```bash
curl http://127.0.0.1:8000/api/data/metadata
```

Réponse:
```json
{
  "total_rows": 100000,
  "columns": ["id", "name", "category", "price", "stock", "region", "rating"],
  "estimated_size_mb": 35.5,
  "sample_row": {...}
}
```

### GET `/api/data/rows`
Retourne les lignes avec pagination.

```bash
curl "http://127.0.0.1:8000/api/data/rows?offset=0&limit=10"
```

Paramètres:
- `offset`: Index de départ (défaut: 0)
- `limit`: Nombre de lignes (défaut: 50, max: 1000)

### GET `/api/data/query`
Filtre les données par colonne et valeur.

```bash
curl "http://127.0.0.1:8000/api/data/query?column=category&value=Electronics&limit=10"
```

Paramètres:
- `column`: Nom de la colonne (obligatoire)
- `value`: Valeur à chercher (obligatoire)
- `limit`: Nombre max de résultats (défaut: 50, max: 1000)

### GET `/health`
Vérification de la santé de l'API.

```bash
curl http://127.0.0.1:8000/health
```

## 💻 Exemples d'Utilisation

### Python

```python
import requests

# Obtenir les métadonnées
response = requests.get("http://127.0.0.1:8000/api/data/metadata")
print(response.json())

# Obtenir 10 lignes
response = requests.get("http://127.0.0.1:8000/api/data/rows?limit=10")
rows = response.json()["rows"]

# Filtrer par catégorie
response = requests.get(
    "http://127.0.0.1:8000/api/data/query",
    params={"column": "category", "value": "Electronics", "limit": 20}
)
results = response.json()["rows"]
```

### JavaScript

```javascript
// Obtenir les métadonnées
fetch("http://127.0.0.1:8000/api/data/metadata")
  .then(res => res.json())
  .then(data => console.log(data));

// Obtenir les lignes
fetch("http://127.0.0.1:8000/api/data/rows?offset=0&limit=10")
  .then(res => res.json())
  .then(data => console.log(data.rows));

// Requête filtrée
fetch("http://127.0.0.1:8000/api/data/query?column=category&value=Books&limit=5")
  .then(res => res.json())
  .then(data => console.log(data.rows));
```

## 🔧 Configuration

Modifiez le fichier `.env` pour personnaliser l'API:

```env
# Serveur
API_HOST=127.0.0.1
API_PORT=8000
WORKERS=1

# CSV
CSV_FILE_PATH=data.csv
CHUNK_SIZE=10000

# Limites
MAX_LIMIT=1000
```

## 📊 Données de Test

Un fichier CSV de test (100k lignes) est généré automatiquement au premier démarrage.

Pour générer un fichier avec un nombre de lignes différent:

```python
from src.utils import generate_sample_csv

generate_sample_csv("data.csv", num_rows=1000000)  # 1 million de lignes
```

## 🏃 Déploiement

### Docker

```bash
# Build l'image
docker build -t csv-api .

# Lancer le container
docker run -p 8000:8000 csv-api
```

### Linux/Ubuntu

```bash
# Installation
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Avec Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

## 🐛 Dépannage

### Python non trouvé

Windows:
- Téléchargez Python depuis https://www.python.org
- **Important**: Cochez "Add Python to PATH"

macOS:
```bash
brew install python3
```

Linux:
```bash
sudo apt install python3
```

### Erreurs de dépendances

```bash
# Nettoyer et réinstaller
pip cache purge
pip install --upgrade pip
pip install -r requirements.txt
```

### Port 8000 occupé

```bash
# Utiliser un port différent
python -m uvicorn src.app:app --port 9000
```

## 📈 Performance

Avec un fichier de 100k lignes (~35 MB):

| Opération | Temps | Mémoire |
|-----------|-------|---------|
| Métadonnées | < 100ms | ~ 5 MB |
| Pagination (50 lignes) | < 50ms | ~ 1 MB |
| Requête filtrée | 1-5s | ~ 5 MB |

## 📚 Documentation Complète

- **Architecture**: Consultez le code source en `src/`
- **Configuration**: Voir `.env.example`
- **Modèles**: Voir `src/models.py`
- **Utilitaires**: Voir `src/utils.py`

## 📝 License

Ce projet est fourni à titre d'exemple éducatif.

## 🙋 Support

Pour toute question ou problème:
1. Vérifiez la documentation Swagger: `/docs`
2. Consultez les logs de l'application
3. Vérifiez les fichiers du projet

---

**Version**: 1.0.0
**Framework**: FastAPI + Uvicorn
**Python**: 3.10+