# 🛒 Olist E-Commerce Analytics Platform

## 📋 Vue d'ensemble

**Olist E-Commerce Analytics Platform** est une solution complète de Business Intelligence développée en Python pour analyser les données de la marketplace brésilienne Olist. Cette plateforme combine un pipeline ETL robuste avec un dashboard interactif multi-onglets, offrant une vision 360° des performances commerciales, logistiques et financières.

### 🎯 Objectifs du projet

- **Analyse géographique** : Cartographie des flux commerciaux par État brésilien
- **Intelligence produit** : Identification des catégories les plus performantes
- **Qualité de service** : Corrélation entre délais de livraison et satisfaction client
- **Analyse financière** : Étude des modes de paiement et comportements de crédit

## 🏗️ Architecture technique

```
📦 olist-analytics/
├── 📁 data/                    # Datasets CSV Olist (9 tables)
├── 📁 src/                     # Code source Python
│   ├── extract.py             # Module d'extraction CSV
│   ├── transform.py           # Nettoyage et feature engineering
│   ├── load.py               # Chargement PostgreSQL
│   ├── app.py                # Dashboard Dash/Plotly
│   ├── eda.py                # Analyses exploratoires de base
│   └── eda_advanced.py       # Analyses multi-tables avancées
├── 📁 tests/                  # Tests unitaires (pytest)
├── 📄 requirements.txt        # Dépendances Python
├── 📄 run.sh                 # Script d'automatisation complète
└── 📄 .env                   # Configuration base de données
```

## 🚀 Installation et démarrage rapide

### Prérequis
- Python 3.8+
- PostgreSQL 12+
- Git

### 1. Clonage et configuration
```bash
git clone <repository-url>
cd olist-analytics
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### 2. Configuration de la base de données
```bash
# Copier et personnaliser le fichier de configuration
cp example.env .env

# Éditer .env avec vos paramètres PostgreSQL
DB_USER=votre_utilisateur
DB_PASSWORD=votre_mot_de_passe
DB_HOST=localhost
DB_PORT=5432
DB_NAME=olist_db
```

### 3. Lancement automatisé
```bash
chmod +x run.sh
./run.sh
```

Le script `run.sh` exécute automatiquement :
1. ✅ Tests unitaires de validation
2. 🔄 Pipeline ETL complet (Extract → Transform → Load)
3. 🚀 Lancement du dashboard sur http://127.0.0.1:8050

## 📊 Dashboard Analytics - Guide des visualisations

### 🗺️ **Onglet 1 : Logistique & Géographie**

#### **Carte interactive Mapbox**
- **Objectif** : Visualiser la densité géographique des commandes et du chiffre d'affaires par État
- **Pertinence** : Identifier les marchés prioritaires et optimiser la stratégie logistique
- **Métriques** : Taille des bulles = volume de commandes, couleur = chiffre d'affaires
- **Insight business** : São Paulo (SP) et Rio de Janeiro (RJ) dominent, mais des États comme Minas Gerais offrent un potentiel inexploité

#### **Graphique en barres - Classement des États**
- **Objectif** : Hiérarchiser les États par performance financière
- **Pertinence** : Prioriser les investissements marketing et logistiques
- **Insight business** : Les 5 premiers États représentent ~70% du CA total

### 📦 **Onglet 2 : Analyse Catalogue Produits**

#### **Treemap des catégories**
- **Objectif** : Représentation proportionnelle des ventes par catégorie
- **Pertinence** : Optimiser la stratégie d'assortiment et les négociations fournisseurs
- **Métriques** : Taille = chiffre d'affaires, couleur = volume d'unités vendues
- **Insight business** : "Health & Beauty" et "Watches & Gifts" sont les locomotives, mais "Computers" a une marge unitaire élevée

### ⭐ **Onglet 3 : Qualité & Satisfaction**

#### **Graphique de corrélation Délai/Satisfaction**
- **Objectif** : Démontrer l'impact direct des délais de livraison sur la satisfaction client
- **Pertinence** : Justifier les investissements dans l'amélioration logistique
- **Métriques** : Axe X = note de satisfaction (1-5), Axe Y = délai moyen de livraison
- **Insight business** : Chaque jour de délai supplémentaire fait chuter la note moyenne de 0,3 point

### 💳 **Onglet 4 : Financement & Paiements**

#### **Graphique circulaire - Répartition des paiements**
- **Objectif** : Analyser la préférence des modes de paiement par volume financier
- **Pertinence** : Négocier les commissions bancaires et adapter l'UX checkout
- **Insight business** : Les cartes de crédit dominent (76%), mais Boleto reste significatif (19%)

#### **Histogramme des mensualités**
- **Objectif** : Comprendre le comportement de crédit à la consommation
- **Pertinence** : Développer des offres de financement adaptées
- **Insight business** : 85% des clients préfèrent payer comptant, mais 12% utilisent 2-3 mensualités

## 🗄️ Vues SQL avancées pour le dashboard

### Vue 1 : Géographie avancée (view_dash_geo)
```sql
-- ==============================================================================
-- 1. VUE GÉOGRAPHIQUE AVANCÉE (view_dash_geo)
-- Agrégation des flux financiers et calcul de la moyenne barycentrique des coordonnées
-- géographiques par État brésilien pour l'affichage de la carte Mapbox.
-- ==============================================================================
CREATE OR REPLACE VIEW view_dash_geo AS
SELECT
    c.customer_state AS etat,
    AVG(g.geolocation_lat) AS lat,
    AVG(g.geolocation_lng) AS lng,
    COUNT(DISTINCT o.order_id) AS total_commandes,
    ROUND(SUM(p.payment_value)::numeric, 2) AS chiffre_affaires
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN geolocation g ON c.customer_zip_code_prefix = g.geolocation_zip_code_prefix
JOIN payments p ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state;
```

### Vue 2 : Analyse financière et paiements (view_dash_payments)
```sql
-- ==============================================================================
-- 2. VUE ANALYSE FINANCIÈRE ET MODALITÉS DE PAIEMENT (view_dash_payments)
-- Synthèse des volumes financiers par méthode de paiement et calcul de la
-- tendance d'utilisation du crédit à la consommation.
-- ==============================================================================
CREATE OR REPLACE VIEW view_dash_payments AS
SELECT
    payment_type,
    COUNT(order_id) AS nombre_transactions,
    ROUND(SUM(payment_value)::numeric, 2) AS total_montant,
    ROUND(AVG(payment_installments)::numeric, 1) AS mensualites_moyennes
FROM payments
GROUP BY payment_type;
```

## 🧪 Tests et qualité du code

### Exécution des tests
```bash
# Tests unitaires complets
pytest tests/ -v

# Tests avec couverture
pytest tests/ --cov=src --cov-report=html
```

### Structure des tests
- **test_extract.py** : Validation du chargement CSV et mapping des tables
- **test_transform.py** : Vérification des transformations de dates et feature engineering

## 📈 Pipeline ETL détaillé

### 1. **Extract** (src/extract.py)
- Chargement automatique des 9 fichiers CSV Olist
- Mapping intelligent des noms de tables
- Gestion d'erreurs robuste

### 2. **Transform** (src/transform.py)
- Conversion des colonnes temporelles
- Calcul du délai de livraison (feature engineering)
- Nettoyage des valeurs manquantes

### 3. **Load** (src/load.py)
- Injection PostgreSQL par chunks (optimisation mémoire)
- Remplacement des tables existantes
- Logging détaillé des opérations

## 🔍 Analyses exploratoires

### Analyses de base (src/eda.py)
- Statistiques descriptives des délais de livraison
- Détection d'outliers (Q3 + 1.5*IQR)
- Évolution temporelle du volume de commandes

### Analyses avancées (src/eda_advanced.py)
- Top États par chiffre d'affaires
- Catégories de produits les plus rentables
- Corrélation délai/satisfaction client

## 🛠️ Technologies utilisées

| Composant | Technologie | Version |
|-----------|-------------|---------|
| **Backend** | Python | 3.8+ |
| **Base de données** | PostgreSQL | 12+ |
| **ETL** | Pandas + SQLAlchemy | 2.2.3+ |
| **Visualisation** | Plotly + Dash | 5.24.1+ |
| **Tests** | Pytest | Latest |
| **Cartographie** | Mapbox | Intégré Plotly |

## 📋 Données sources

Le projet utilise le dataset public **Brazilian E-Commerce Public Dataset by Olist** comprenant :

- **olist_customers_dataset.csv** : 99,441 clients uniques
- **olist_orders_dataset.csv** : 99,441 commandes (2016-2018)
- **olist_order_items_dataset.csv** : 112,650 articles vendus
- **olist_products_dataset.csv** : 32,951 produits
- **olist_sellers_dataset.csv** : 3,095 vendeurs
- **olist_order_payments_dataset.csv** : 103,886 transactions
- **olist_order_reviews_dataset.csv** : 99,224 avis clients
- **olist_geolocation_dataset.csv** : 1M+ coordonnées GPS
- **product_category_name_translation.csv** : Traduction PT→EN

## 🚀 Déploiement et production

### Variables d'environnement requises
```bash
DB_USER=production_user
DB_PASSWORD=secure_password
DB_HOST=production_host
DB_PORT=5432
DB_NAME=olist_production
```

### Recommandations production
- Utiliser un reverse proxy (Nginx)
- Configurer SSL/TLS
- Implémenter un cache Redis pour les requêtes lourdes
- Monitorer avec Prometheus/Grafana

## 🤝 Contribution

1. Fork du projet
2. Création d'une branche feature (`git checkout -b feature/nouvelle-analyse`)
3. Commit des modifications (`git commit -m 'Ajout analyse cohort'`)
4. Push vers la branche (`git push origin feature/nouvelle-analyse`)
5. Création d'une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 📞 Support

Pour toute question ou suggestion :
- 📧 Email : essimbilouist@gmail.com
---