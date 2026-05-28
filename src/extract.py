import os
import pandas as pd
from typing import Dict

def extract_all_csv(data_dir: str) -> Dict[str, pd.DataFrame]:
    """
    Scanne le dossier data et charge automatiquement tous les fichiers CSV 
    dans un dictionnaire de DataFrames.
    
    Args:
        data_dir (str): Chemin vers le dossier contenant les fichiers CSV.
        
    Returns:
        Dict[str, pd.DataFrame]: Un dictionnaire où la clé est le nom abrégé 
                                 de la table et la valeur est son DataFrame.
    """
    data_dict = {}
    
    # Mapping pour renommer proprement nos clés de dictionnaire
    name_mapping = {
        'olist_customers_dataset.csv': 'customers',
        'olist_geolocation_dataset.csv': 'geolocation',
        'olist_order_items_dataset.csv': 'order_items',
        'olist_order_payments_dataset.csv': 'payments',
        'olist_order_reviews_dataset.csv': 'reviews',
        'olist_orders_dataset.csv': 'orders',
        'olist_products_dataset.csv': 'products',
        'olist_sellers_dataset.csv': 'sellers',
        'product_category_name_translation.csv': 'category_translation'
    }
    
    if not os.path.exists(data_dir):
        print(f"Erreur : Le dossier {data_dir} n'existe pas.")
        return data_dict

    print("Début de l'extraction de tous les fichiers CSV...")
    
    for filename in os.listdir(data_dir):
        if filename.endswith('.csv') and filename in name_mapping:
            file_path = os.path.join(data_dir, filename)
            short_name = name_mapping[filename]
            
            try:
                # Lecture du fichier
                df = pd.read_csv(file_path)
                data_dict[short_name] = df
                print(f"  {filename} chargé -> Clé: '{short_name}' ({df.shape[0]} lignes)")
            except Exception as e:
                print(f"  Erreur sur le fichier {filename} : {e}")
                
    print(f"Extraction terminée. {len(data_dict)} tables prêtes en mémoire.\n")
    return data_dict

if __name__ == "__main__":
    # Test local
    DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
    all_data = extract_all_csv(DATA_DIR)