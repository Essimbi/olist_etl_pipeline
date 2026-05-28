import pandas as pd
from dash import Dash, html, dcc
import plotly.express as px
from load import get_db_engine

# 1. Initialisation de l'application Dash
app = Dash(__name__)

# 2. Extraction des données agrégées depuis PostgreSQL
def fetch_all_dashboard_data():
    engine = get_db_engine()
    
    # Onglet 1 : Géo (Carte + Bar)
    df_geo_map = pd.read_sql("SELECT * FROM view_dash_geo;", engine)
    
    # Onglet 2 : Produits (Treemap + Top 10)
    q_prod = """
    SELECT t.product_category_name_english AS categorie, 
           COUNT(oi.product_id) AS unites, ROUND(SUM(oi.price)::numeric, 2) AS ventes
    FROM order_items oi JOIN products p ON oi.product_id = p.product_id
    JOIN category_translation t ON p.product_category_name = t.product_category_name
    GROUP BY t.product_category_name_english ORDER BY ventes DESC LIMIT 15;
    """
    df_prod = pd.read_sql(q_prod, engine)
    
    # Onglet 3 : Satisfaction
    q_sat = """
    SELECT r.review_score::text AS note, COUNT(o.order_id) AS nombre_commandes,
           ROUND(AVG(o.delivery_time_days)::numeric, 1) AS delai_jours
    FROM orders o JOIN reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered' AND o.delivery_time_days IS NOT NULL
    GROUP BY r.review_score ORDER BY r.review_score DESC;
    """
    df_sat = pd.read_sql(q_sat, engine)
    
    # Onglet 4 : Financements
    df_pay = pd.read_sql("SELECT * FROM view_dash_payments;", engine)
    
    q_installments = """
    SELECT payment_installments AS mensualites, COUNT(order_id) AS total_commandes
    FROM payments 
    WHERE payment_installments > 0
    GROUP BY payment_installments ORDER BY payment_installments LIMIT 12;
    """
    df_inst = pd.read_sql(q_installments, engine)
    
    return df_geo_map, df_prod, df_sat, df_pay, df_inst

# Chargement de toutes les sources de données
df_geo_map, df_prod, df_sat, df_pay, df_inst = fetch_all_dashboard_data()


# 3. Création de TOUS les graphiques Plotly
# --- ONGLET 1 : GÉO ---
fig_map = px.scatter_mapbox(df_geo_map, lat="lat", lon="lng", size="total_commandes", color="chiffre_affaires",
                            hover_name="etat", size_max=40, zoom=3, mapbox_style="carto-positron",
                            title="Densité des Commandes et Chiffre d'Affaires par État au Brésil")
fig_map.update_layout(margin={"r":0,"t":40,"l":0,"b":0})

fig_geo_bar = px.bar(df_geo_map.sort_values(by='chiffre_affaires', ascending=False), x='etat', y='chiffre_affaires', 
                     color='chiffre_affaires', title="Classement des États par Chiffre d'Affaires")

# --- ONGLET 2 : PRODUITS ---
fig_tree = px.treemap(df_prod, path=['categorie'], values='ventes', color='unites',
                      title="Treemap des Ventes par Catégorie (Taille = CA, Couleur = Quantité)",
                      color_continuous_scale='Blues')

# --- ONGLET 3 : SATISFACTION ---
fig_sat = px.bar(df_sat, x='note', y='delai_jours', color='delai_jours', color_continuous_scale='Reds',
                 title="Impact logistique : Plus la livraison est longue, plus la note chute",
                 labels={'note': 'Note de satisfaction', 'delai_jours': 'Délai de livraison moyen (Jours)'})
fig_sat.update_layout(xaxis_type='category')

# --- ONGLET 4 : FINANCEMENTS ---
fig_pie_pay = px.pie(df_pay, values='total_montant', names='payment_type', hole=0.4,
                     title="Répartition des Moyens de Paiement (Volume Financier)")

fig_inst_bar = px.bar(df_inst, x='mensualites', y='total_commandes', 
                      title="Nombre de Mensualités choisies par les Clients (Achat à crédit)",
                      labels={'mensualites': 'Nombre de mois de crédit', 'total_commandes': 'Volume de transactions'},
                      color_discrete_sequence=['#9B59B6'])
fig_inst_bar.update_layout(xaxis_type='category')


# 4. Layout de l'application avec structure à 4 Onglets
app.layout = html.Div(style={'fontFamily': 'Arial, sans-serif', 'backgroundColor': '#F4F6F7', 'padding': '20px'}, children=[
    
    html.H1("Olist E-Commerce - 360° Business Intelligence Platform", 
            style={'textAlign': 'center', 'color': '#2C3E50', 'fontWeight': 'bold', 'marginBottom': '35px'}),
    
    dcc.Tabs(style={'fontWeight': 'bold'}, children=[
        
        # Onglet 1
        dcc.Tab(label='Logistique & Géographie', children=[
            html.Div(style={'display': 'flex', 'justifyContent': 'space-between', 'marginTop': '20px'}, children=[
                html.Div(style={'width': '49%', 'backgroundColor': '#FFF', 'padding': '15px', 'borderRadius': '8px'}, children=[dcc.Graph(figure=fig_map)]),
                html.Div(style={'width': '49%', 'backgroundColor': '#FFF', 'padding': '15px', 'borderRadius': '8px'}, children=[dcc.Graph(figure=fig_geo_bar)])
            ])
        ]),
        
        # Onglet 2
        dcc.Tab(label='Analyse Catalogue Produits', children=[
            html.Div(style={'padding': '20px', 'backgroundColor': '#FFFFFF', 'marginTop': '20px', 'borderRadius': '8px'}, children=[
                dcc.Graph(figure=fig_tree)
            ])
        ]),
        
        # Onglet 3
        dcc.Tab(label='Qualité & Satisfaction', children=[
            html.Div(style={'padding': '20px', 'backgroundColor': '#FFFFFF', 'marginTop': '20px', 'borderRadius': '8px'}, children=[
                dcc.Graph(figure=fig_sat)
            ])
        ]),
        
        # Onglet 4
        dcc.Tab(label='Financement & Paiements', children=[
            html.Div(style={'display': 'flex', 'justifyContent': 'space-between', 'marginTop': '20px'}, children=[
                html.Div(style={'width': '49%', 'backgroundColor': '#FFF', 'padding': '15px', 'borderRadius': '8px'}, children=[dcc.Graph(figure=fig_pie_pay)]),
                html.Div(style={'width': '49%', 'backgroundColor': '#FFF', 'padding': '15px', 'borderRadius': '8px'}, children=[dcc.Graph(figure=fig_inst_bar)])
            ])
        ])
    ])
])

if __name__ == '__main__':
    app.run(debug=True, port=8050)