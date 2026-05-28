import pandas as pd
from load import get_db_engine

def run_exploratory_analysis():
    """
    Se connecte à PostgreSQL, extrait les données chargées
    et réalise des analyses statistiques et temporelles descriptives.
    """
    engine = get_db_engine()
    
    print("Extraction des données depuis PostgreSQL pour analyse...")
    # Requête SQL pour récupérer nos données nettoyées
    query = "SELECT order_purchase_timestamp, order_status, delivery_time_days FROM orders;"
    
    try:
        # Pandas peut lire directement le résultat d'une requête SQL
        df = pd.read_sql(query, con=engine)
        print(f"Données récupérées avec succès : {len(df)} lignes.\n")
        
        # --- ANALYSE 1 : Analyse Descriptive Globale ---
        print("--- STATISTIQUES DESCRIPTIVES DU TEMPS DE LIVRAISON (en jours) ---")
        # On filtre sur les valeurs non vides pour l'analyse statistique
        delivery_stats = df['delivery_time_days'].dropna().describe()
        print(delivery_stats)
        print("-" * 60)
        
        # --- ANALYSE 2 : Détection d'Outliers (Anomalies) ---
        print("\n--- DÉTECTION DES OUTLIERS (Livraisons anormalement longues) ---")
        q3 = delivery_stats['75%']
        iqr = q3 - delivery_stats['25%']
        threshold = q3 + (1.5 * iqr)
        
        outliers_count = (df['delivery_time_days'] > threshold).sum()
        max_delivery = df['delivery_time_days'].max()
        print(f"Seuil statistique d'anomalie (Q3 + 1.5*IQR) : {threshold:.1f} jours.")
        print(f"Nombre de commandes considérées comme hors-normes : {outliers_count} commandes.")
        print(f"Temps de livraison record (outlier maximum) : {max_delivery:.0f} jours.")
        print("-" * 60)

        # --- ANALYSE 3 : Évolution Temporelle (Agrégation par Mois) ---
        print("\n--- TENDANCE TEMPORELLE (Volume de commandes par mois) ---")
        # On s'assure que la colonne est bien au format datetime
        df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'])
        
        # Extraction de la période (Année-Mois) pour l'agrégation
        df['year_month'] = df['order_purchase_timestamp'].dt.to_period('M')
        
        # Compte du nombre de commandes par mois
        monthly_orders = df.groupby('year_month').size().to_frame(name='total_orders')
        print(monthly_orders.tail(10)) # Affiche les 10 derniers mois disponibles
        
    except Exception as e:
        print(f"Erreur lors de l'analyse EDA : {e}")

if __name__ == "__main__":
    run_exploratory_analysis()