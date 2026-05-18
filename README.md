# DataOps ETL — pandas + PostgreSQL + pytest + GitHub Actions

> Pipeline ETL complet : Extract (CSV) → Transform (pandas) → Load (PostgreSQL)
> Projet pédagogique — Dr. Abdelhak Touiti — DevOps & DataOps Jour 2

![CI](https://github.com/VOTRE_USER/VOTRE_REPO/actions/workflows/ci.yml/badge.svg)



## Architecture du projet


dataops_etl/
├── src/
│   ├── extract.py          # E : lit le CSV → DataFrame brut
│   ├── transform.py        # T : clean() + aggregate_by_month() + aggregate_by_category()
│   ├── load.py             # L : écrit les DataFrames dans PostgreSQL
│   └── run.py              # Orchestrateur E→T→L + logging
├── data/
│   └── ventes.csv          # Fichier source (10 lignes dont 2 invalides)
├── tests/
│   ├── conftest.py         # Fixtures DataFrames + connexion DB
│   ├── test_transforms.py  # Tests unitaires pandas (SANS base de données)
│   └── test_load.py        # Tests intégration load dans PostgreSQL
├── .github/
│   └── workflows/
│       └── ci.yml          # Workflow GitHub Actions
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
└── README.md




## Principe ETL vs ELT

| ETL (ce projet) | ELT |
|||
| Transform **avant** de charger | Charge brut, transforme en SQL |
| Fonctions pandas testables sans DB | Transformations couplées à la DB |
| Tests unitaires ultra-rapides | Tests nécessitent toujours la DB |



## Prérequis

- Python 3.10+
- Docker Desktop
- Git



## Démarrage rapide

### 1. Cloner et installer

bash
git clone https://github.com/VOTRE_USER/VOTRE_REPO.git
cd dataops_etl
pip install -r requirements.txt


### 2. Lancer PostgreSQL (entrepôt)

bash
docker-compose up -d
docker ps
# Vérification :
docker exec -it etl_warehouse psql -U etl_user -d warehouse -c "\l"


### 3. Exécuter le pipeline ETL

bash
python src/run.py


Sortie attendue :

=== Pipeline ETL DataOps ===

[1/3] Extract...
[Extract] 10 lignes lues depuis data/ventes.csv

[2/3] Transform (pandas)...
  2 lignes invalides ecartees
  8 lignes valides
  CA total : 1290.40 EUR
  Agregation par mois (3 mois)
  Agregation par categorie (3 categories)

[3/3] Load (PostgreSQL)...
  ventes_propres   : 8 lignes
  ca_par_mois      : 3 lignes
  ca_par_categorie : 3 lignes

[DONE] Pipeline ETL termine avec succes.


### 4. Vérifier dans PostgreSQL

bash
docker exec -it etl_warehouse psql -U etl_user -d warehouse -c \
  "SELECT * FROM ca_par_mois ORDER BY mois;"



   mois    | chiffre_affaires | nb_transactions
--++--
 2024-01   |           485.50 |               3
 2024-02   |           315.40 |               3
 2024-03   |           505.00 |               2




## Tests

### Tests unitaires (sans base de données)

bash
pytest tests/test_transforms.py -v


Ces tests valident `clean()`, `aggregate_by_month()` et `aggregate_by_category()` **sans lancer PostgreSQL**.

### Tests d'intégration (nécessite PostgreSQL)

bash
pytest tests/test_load.py -v


### Tous les tests + coverage

bash
pytest --cov=src --cov-report=term-missing




## Valeurs de référence (jeu de données complet)

| Métrique | Valeur |
|||
| Lignes brutes | 10 |
| Lignes invalides | 2 (email vide + montant négatif) |
| Lignes valides après `clean()` | 8 |
| CA total | **1 290,40 EUR** |
| CA janvier 2024 | 485,50 EUR |
| CA février 2024 | 315,40 EUR |
| CA mars 2024 | 505,00 EUR |
| Mois distincts | 3 |



## Tables PostgreSQL créées

| Table | Description |
|||
| `ventes_propres` | Données nettoyées (8 lignes) |
| `ca_par_mois` | Agrégat mensuel (3 mois) |
| `ca_par_categorie` | Agrégat par catégorie *(bonus)* |
| `run_log` | Journal d'exécution du pipeline |



## CI/CD — GitHub Actions

Le workflow `.github/workflows/ci.yml` :
1. Démarre un service PostgreSQL
2. Installe les dépendances
3. Exécute les tests unitaires pandas (sans DB)
4. Exécute les tests d'intégration (avec PostgreSQL)
5. Génère un rapport de couverture

