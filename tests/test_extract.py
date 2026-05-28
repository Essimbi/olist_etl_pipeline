import os
import pytest
import pandas as pd
from src.extract import extract_all_csv

@pytest.fixture
def fake_data_dir(tmpdir):
    """Fixture qui crée un dossier temporaire avec un faux fichier CSV."""
    # tmpdir est un utilitaire natif de pytest pour gérer les fichiers temporaires
    d = tmpdir.mkdir("sub")
    p = d.join("olist_orders_dataset.csv")
    p.write("order_id,customer_id,order_status\n123,456,delivered\n789,012,canceled")
    return str(d)

def test_extract_all_csv(fake_data_dir):
    """Vérifie que l'extraction mappe correctement le fichier et remonte les données."""
    datasets = extract_all_csv(fake_data_dir)
    
    # Vérifications
    assert "orders" in datasets
    assert isinstance(datasets["orders"], pd.DataFrame)
    assert len(datasets["orders"]) == 2
    assert datasets["orders"].iloc[0]["order_id"] == 123