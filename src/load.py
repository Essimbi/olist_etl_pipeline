import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from extract import extract_all_csv
from transform import transform_orders # On garde notre nettoyage d'orders précédent

load_dotenv()

def get_db_engine():
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")
    return create_engine(f"postgresql://{user}:{password}@{host}:{port}/{db_name}")

def load_all_data_to_postgres():
    """
    Pipeline principal de chargement de l'ensemble des 9 tables dans PostgreSQL.
    """
    DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
    
    # 1. Extraction globale
    datasets = extract_all_csv(DATA_DIR)
    
    if not datasets:
        print("Aucune donnée à charger.")
        return
        
    # 2. Transformation (On applique notre nettoyage sur la table orders)
    if 'orders' in datasets:
        datasets['orders'] = transform_orders(datasets['orders'])
        
    # 3. Chargement séquentiel
    engine = get_db_engine()
    print("Amorce du chargement global dans PostgreSQL...")
    
    for table_name, df in datasets.items():
        try:
            print(f" Écriture de la table '{table_name}'...")
            df.to_sql(
                name=table_name,
                con=engine,
                if_exists='replace',
                index=False,
                method='multi',
                chunksize=5000
            )
            print(f"  Table '{table_name}' injectée avec succès.")
        except Exception as e:
            print(f"  Échec de l'injection pour la table '{table_name}' : {e}")
            
    print("\n🏁 Tout le modèle de données Olist est désormais hébergé sur PostgreSQL !")

if __name__ == "__main__":
    load_all_data_to_postgres()