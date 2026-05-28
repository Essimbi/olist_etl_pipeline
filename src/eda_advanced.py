import pandas as pd
from load import get_db_engine

def run_advanced_analysis():
    engine = get_db_engine()
    print(" --- LANCEMENT DE L'ANALYSE EXPLORATOIRE MULTI-TABLES (SQL JOIN) ---\n")
    
    try:
        # --- ANALYSE 1 : Top États par Chiffre d'Affaires et Délai Moyen ---
        print(" 1. Analyse Géographique (Top 5 des États des clients) :")
        query_geo = """
        SELECT 
            c.customer_state AS etat,
            COUNT(DISTINCT o.order_id) AS total_commandes,
            ROUND(AVG(o.delivery_time_days)::numeric, 1) AS delai_moyen_jours,
            ROUND(SUM(p.payment_value)::numeric, 2) AS chiffre_affaires
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN payments p ON o.order_id = p.order_id
        WHERE o.order_status = 'delivered' AND o.delivery_time_days IS NOT NULL
        GROUP BY c.customer_state
        ORDER BY chiffre_affaires DESC
        LIMIT 5;
        """
        df_geo = pd.read_sql(query_geo, con=engine)
        print(df_geo.to_string(index=False))
        print("-" * 70)
        
        # --- ANALYSE 2 : Top 10 des catégories de produits les plus vendues (en Anglais) ---
        print("\n 2. Top 5 des Catégories de Produits les plus rentables (USD) :")
        query_products = """
        SELECT 
            t.product_category_name_english AS categorie,
            COUNT(oi.product_id) AS unites_vendues,
            ROUND(SUM(oi.price)::numeric, 2) AS total_ventes
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        JOIN category_translation t ON p.product_category_name = t.product_category_name
        GROUP BY t.product_category_name_english
        ORDER BY total_ventes DESC
        LIMIT 5;
        """
        df_prod = pd.read_sql(query_products, con=engine)
        print(df_prod.to_string(index=False))
        print("-" * 70)
        
        # --- ANALYSE 3 : Corrélation entre Note de Satisfaction et Délai de Livraison ---
        print("\n 3. Impact du Délai de Livraison sur la Note de Satisfaction (1 à 5) :")
        query_reviews = """
        SELECT 
            r.review_score AS note,
            COUNT(o.order_id) AS nombre_commandes,
            ROUND(AVG(o.delivery_time_days)::numeric, 1) AS delai_moyen_jours
        FROM orders o
        JOIN reviews r ON o.order_id = r.order_id
        WHERE o.order_status = 'delivered' AND o.delivery_time_days IS NOT NULL
        GROUP BY r.review_score
        ORDER BY r.review_score DESC;
        """
        df_reviews = pd.read_sql(query_reviews, con=engine)
        print(df_reviews.to_string(index=False))
        print("-" * 70)

    except Exception as e:
        print(f" Erreur lors de l'exécution de l'analyse : {e}")

if __name__ == "__main__":
    run_advanced_analysis()