import pytest
import pandas as pd
import numpy as np
from src.transform import transform_orders

@pytest.fixture
def sample_raw_orders():
    """Génère un DataFrame brut de test contenant des dates en texte et une ligne vide."""
    data = {
        'order_id': ['O1', 'O2', 'O3'],
        'order_status': ['delivered', 'delivered', 'canceled'],
        'order_purchase_timestamp': ['2018-01-01 10:00:00', '2018-01-05 10:00:00', '2018-01-10 10:00:00'],
        'order_delivered_customer_date': ['2018-01-05 10:00:00', '2018-01-06 10:00:00', np.nan],
        'order_estimated_delivery_date': ['2018-01-10 10:00:00', '2018-01-12 10:00:00', '2018-01-20 10:00:00']
    }
    return pd.DataFrame(data)

def test_transform_orders_dates_conversion(sample_raw_orders):
    """Vérifie que les chaînes de caractères de dates sont bien converties en datetime."""
    df_clean = transform_orders(sample_raw_orders)
    
    assert pd.api.types.is_datetime64_any_dtype(df_clean['order_purchase_timestamp'])
    assert pd.api.types.is_datetime64_any_dtype(df_clean['order_delivered_customer_date'])

def test_transform_orders_feature_engineering(sample_raw_orders):
    """Vérifie le calcul correct de la colonne delivery_time_days."""
    df_clean = transform_orders(sample_raw_orders)
    
    # Ligne 0 : Du 1er au 5 Janvier = 4 jours de livraison
    assert df_clean.loc[0, 'delivery_time_days'] == 4
    # Ligne 2 : Pas de livraison (canceled) -> Doit être NaN/NaT
    assert pd.isna(df_clean.loc[2, 'delivery_time_days'])