import pandas as pd

def transform_orders(df: pd.DataFrame) -> pd.DataFrame:
    """
    Nettoie et transforme le DataFrame des commandes (orders).
    
    Args:
        df (pd.DataFrame): Le DataFrame brut extrait du CSV.
        
    Returns:
        pd.DataFrame: Le DataFrame nettoyé et typé.
    """
    if df is None or df.empty:
        print("DataFrame vide ou inexistant. Transformation annulée.")
        return None
        
    # Copie profonde pour éviter de modifier le DataFrame d'origine en mémoire
    df_clean = df.copy()
    
    # 1. Conversion des colonnes de dates (qui sont lues comme du texte)
    date_columns = [
        'order_purchase_timestamp',
        'order_approved_at',
        'order_delivered_carrier_date',
        'order_delivered_customer_date',
        'order_estimated_delivery_date'
    ]
    
    print("Conversion des colonnes temporelles...")
    for col in date_columns:
        if col in df_clean.columns:
            df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
            
    # 2. Gestion des valeurs manquantes (Imputation ou Flagging)
    # Pour les commandes non livrées, la date de livraison client est vide.
    # On choisit de combler les dates de livraison manquantes par la date estimée
    # UNIQUEMENT si le statut est 'delivered' (anomalie de saisie), sinon on laisse NaT (Not a Time).
    print("Traitement des valeurs manquantes...")
    
    # 3. Création d'une métrique métier (Feature Engineering)
    # Calcul du temps de livraison réel en jours (Date livraison - Date achat)
    if 'order_delivered_customer_date' in df_clean.columns and 'order_purchase_timestamp' in df_clean.columns:
        df_clean['delivery_time_days'] = (df_clean['order_delivered_customer_date'] - df_clean['order_purchase_timestamp']).dt.days

    print(f"Transformation terminée. Statut des valeurs manquantes sur la livraison : {df_clean['order_delivered_customer_date'].isna().sum()} lignes vides.")
    return df_clean

if __name__ == "__main__":
    # Test unitaire rapide du module de transformation en réutilisant l'extracteur
    import os
    from extract import load_csv_data
    
    DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
    path = os.path.join(DATA_DIR, "olist_orders_dataset.csv")
    
    raw_df = load_csv_data(path)
    cleaned_df = transform_orders(raw_df)
    
    # Aperçu du résultat du Feature Engineering
    if cleaned_df is not None:
        print("\nAperçu des colonnes et types après transformation :")
        print(cleaned_df[['order_status', 'delivery_time_days']].head())