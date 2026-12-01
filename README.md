# MEL Transport Watcher (V'Lille)

Pipeline ETL automatisé en Python pour collecter, stocker et analyser les données de mobilité urbaine de la **Métropole Européenne de Lille (MEL)** — notamment le suivi des stations et des emprunts **V'Lille** — dans une base relationnelle SQLite.

## Objectifs du projet

* **Collecte automatisée :** récupérer les relevés de stations (instantanés) et l'historique des emprunts via les API Open Data de la MEL.
* **Ingestion incrémentale :** reprendre la collecte d'emprunts à partir du volume déjà présent en base afin d'éviter les doublons inutiles.
* **Modélisation relationnelle :** structurer les données autour des entités clés (`stations`, `releves_vlille`, `emprunts_vlille`) et exposer des requêtes analytiques (ex. routes les plus fréquentées, usage horaire).
* **Exploitation en ligne de commande et planification :** piloter l'ingestion via `argparse`, suivre l'exécution via `logging` et automatiser le tout via une tâche planifiée (Windows Task Scheduler).

## Architecture du projet

```text
projet-mel-transport-watcher/
├── analytics/
│   └── vlille_stats.py    # Analyses statistiques et exploitation des données V'Lille
├── data/
│   └── vlille.db          # Base de données SQLite locale (ignorée par Git selon usage)
├── database/
│   └── repository.py      # Initialisation SQLite, écritures, requêtes analytiques et compteurs
├── scripts/
│   └── ingest.py          # Point d'entrée CLI (argparse, logging, orchestration ETL)
├── services/
│   ├── emprunts.py        # Client API pour l'historique des emprunts V'Lille
│   ├── routing.py         # Service de calcul / récupération d'itinéraires
│   └── vlille.py          # Client API pour l'état / relevés des stations V'Lille
├── .gitignore             # Fichiers et dossiers exclus du suivi Git (venv, __pycache__, etc.)
├── README.md              # Documentation du projet
└── requirements.txt       # Dépendances Python du projet
```

## Installation

1. **Cloner le dépôt et se placer à la racine :**
   ```bash
   git clone <URL_DU_DEPOT>
   cd projet-mel-transport-watcher
   ```

2. **Créer et activer un environnement virtuel :**
   ```bash
   python -m venv venv
   # Windows (Git Bash / PowerShell / CMD)
   venv\Scripts\activate
   # Linux / macOS
   source venv/bin/activate
   ```

3. **Installer les dépendances :**
   ```bash
   pip install -r requirements.txt
   ```

## Utilisation (CLI)

Toujours lancer le script en tant que module depuis la **racine du projet** afin que les imports (`services`, `database`) et les chemins relatifs soient résolus correctement :

```bash
# Afficher l'aide et les options disponibles
python -m scripts.ingest --help

# Exécution complète (emprunts incrémentaux + relevé des stations)
python -m scripts.ingest

# Relevé temps réel uniquement (sans collecte d'emprunts)
python -m scripts.ingest --skip-rentals

# Collecte d'emprunts ciblée uniquement (sans relevé de stations)
python -m scripts.ingest --skip-snapshot --rentals-limit 5000 --page-size 500
```

## Automatisation (Windows Planificateur de tâches)

Pour exécuter le pipeline périodiquement en arrière-plan :

1. Créer une tâche dans le **Planificateur de tâches** (`taskschd.msc`) avec le déclencheur souhaité (ex. toutes les 30 minutes).
2. Dans **Actions → Modifier**, renseigner :
   * **Programme / script :** `C:\chemin\vers\projet-mel-transport-watcher\venv\Scripts\python.exe`
   * **Ajouter des arguments :** `-m scripts.ingest --skip-rentals` *(ou `-m scripts.ingest`)*
   * **Commencer dans :** `C:\chemin\vers\projet-mel-transport-watcher`

## Évolutions prévues

* Mise en place de tests unitaires avec `pytest` (clients API, dépôt SQLite, logique incrémentale).
* Ajout de nouveaux connecteurs de transport MEL (ex. bus / métro Ilévia).
* Création d'un tableau de bord interactif (ex. Streamlit) sur les requêtes analytiques.