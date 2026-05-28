#!/bin/bash

# Couleurs pour le terminal (Rendu professionnel)
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0;3m' # Pas de couleur
BOLD='\033[1m'

echo -e "${BLUE}${BOLD}======================================================================${NC}"
echo -e "${BLUE}${BOLD} OLIST E-COMMERCE - INITIALISATION DE LA PLATEFORME AUTOMATISÉE${NC}"
echo -e "${BLUE}${BOLD}======================================================================${NC}"

# 1. Vérification et activation de l'environnement virtuel
if [ -d "venv" ]; then
    echo -e "\n${GREEN} Activation de l'environnement virtuel (venv)...${NC}"
    source venv/bin/activate
else
    echo -e "\n${RED} Erreur : L'environnement virtuel 'venv' est introuvable.${NC}"
    echo -e "${YELLOW} Veuillez exécuter 'python3 -m venv venv && pip install -r requirements.txt' d'abord.${NC}"
    exit 1
fi

# 2. Exécution des tests unitaires (Pytest)
echo -e "\n${YELLOW} Étape 1 : Lancement de la suite de tests de conformité...${NC}"
pytest tests/ -v
if [ $? -eq 0 ]; then
    echo -e "${GREEN} Succès : Tous les tests unitaires sont au vert !${NC}"
else
    echo -e "${RED} Échec : Certains tests unitaires ont échoué. Arrêt du pipeline par sécurité.${NC}"
    exit 1
fi

# 3. Exécution du pipeline ETL (Extract, Transform, Load)
echo -e "\n${YELLOW} Étape 2 : Lancement du Pipeline ETL (Chargement global PostgreSQL)...${NC}"
python src/load.py
if [ $? -eq 0 ]; then
    echo -e "${GREEN} Succès : L'ensemble des tables Olist a été injecté en Base de Données.${NC}"
else
    echo -e "${RED} Échec : Une erreur est survenue lors de la phase d'ingestion SQL.${NC}"
    exit 1
fi

# 4. Lancement de la plateforme de Business Intelligence (Dash)
echo -e "\n${YELLOW} Étape 3 : Démarrage du Dashboard de Data Intelligence...${NC}"
echo -e "${GREEN} L'application va être disponible sur : http://127.0.0.1:8050/${NC}"
echo -e "${BLUE}ℹ Appuyez sur [CTRL+C] pour éteindre le serveur de production.${NC}\n"

python src/app.py