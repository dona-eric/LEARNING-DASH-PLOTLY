import yaml, os, logging, json, pathlib
import logging.config
from pathlib import Path
import pandas as pd
from typing import Union, Any, Tuple, Dict, Set
from utils import load_config,load_csv, setup_logging
from dash import dcc, html, Input, Output, State, callback, Dash, dependencies
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns
from plotly.subplots import make_subplots
from plotly import graph_objects as go, figure_factory




""" Initialisation de l'aplication Dash avec la configuration et le logger."""""

app = Dash(__name__, suppress_callback_exceptions=True)
setup_logging()
logger = logging.getLogger("DASHBOARD_PLOTLY_DASH")
logger.info("Demarrage de l'application Dash")

## chargement du fichier csv

df = load_csv()

""" Fonction pour la visualisation des données """
def create_figure(df: pd.DataFrame) -> go.Figure:
    """
    Crée une figure Plotly à partir d'un DataFrame.
    
    Args:
        df (pd.DataFrame): DataFrame contenant les données à visualiser.
    
    Returns:
        go.Figure: Figure Plotly contenant la visualisation.
    """
    """Analyse univariée des variables"""
    
    # capacite moyenne des batteries de chaque modele
    battery_capacity_moy = df.groupby('Vehicle Model')['Battery Capacity (kWh)'].mean().reset_index().sort_values(by='Battery Capacity (kWh)', ascending=False)
    fig_battery = px.bar(battery_capacity_moy, x='Vehicle Model', y='Battery Capacity (kWh)',
                         title='Capacité moyenne des batteries par modèle de véhicule',
                         labels={'Battery Capacity (kWh)': 'Capacité de la batterie (kWh)', 'Vehicle Model': 'Modèle de véhicule'})
    fig_battery.update_layout(xaxis_title='Modèle de véhicule',
                              yaxis_title='Capacité totale de la batterie (kWh)',
                              xaxis_tickangle=-45)
    fig_battery.update_traces(marker=dict(line=dict(width=1.5, color='darkblue')))

    """Relation entre le cout moyen de charge et le taux de chargement"""

    charging_rate_cost = px.scatter(df, x='Charging Cost (USD)', y='Charging Rate (kW)',
                       color='Charger Type',
                       title='Coût de charge vs Taux de charge par type de chargeur')
    charging_rate_cost.update_layout(xaxis_title='Prix de chargement',
                        yaxis_title='Taux de charge (kW)',
                        legend_title_text='Type de chargeur')
    charging_rate_cost.update_traces(marker=dict(size=10, line=dict(width=2, color='DarkSlateGrey')))

    # cout moyen de charge par modèle de véhicule
    fig_2 = px.bar(df, x='Charger Type', y='Charging Cost (USD)',
                   title='Coût de charge par type de chargeur',
                   labels={'Charger Type (kWh)': 'Capacité de la batterie (kWh)', 'Charging Cost (USD)': 'Cout de chargement'})
    fig_2.update_layout(xaxis_title='Type de chargeur',
                        yaxis_title='Coût de charge (USD)')
    fig_2.update_traces(marker=dict(line=dict(width=1.5, color='DarkSlateGrey')))

    # energie consommée par heure de début de charge
    energy_consumed = df.groupby('Charging Start Time')['Energy Consumed (kWh)'].sum().reset_index().sort_values(by='Charging Start Time')
    fig_energy = px.bar(energy_consumed, x='Charging Start Time', y='Energy Consumed (kWh)',
                        title='Énergie consommée par heure de début de charge',
                        labels={'Charging Start Time': 'Heure de début de charge', 'Energy Consumed (kWh)': 'Énergie consommée (kWh)'})
    fig_energy.update_layout(xaxis_title='Heure de début de charge',
                             yaxis_title='Énergie consommée (kWh)',
                             xaxis=dict(tickformat='%H:%M'))
    fig_energy.update_traces(marker=dict(line=dict(width=2.0, color='DarkSlateGrey')))

    # relation entre l'age du vehicule et sa vitesse de charge parcourue
    fig_distance_age = px.violin(df, y='Distance Driven (since last charge) (km)', x='Vehicle Age (years)',
                                 title='Relation entre l\'âge du véhicule et la distance parcourue',
                                 labels={'Vehicle Age (years)': 'Âge du véhicule (années)', 'Distance Driven (km)': 'Distance parcourue (km)'},
                                 box=True, points='all')
    fig_distance_age.update_layout(xaxis_title='Âge du véhicule (années)',
                                   yaxis_title='Distance parcourue (km)',
                                   xaxis=dict(tickmode='linear', dtick=1))
    fig_distance_age.update_traces(marker=dict(line=dict(width=1.5, color='DarkSlateGrey')))


    # energie moyenne consommé par chaque modele de vehicule
    energy_consumed_model = df.groupby('Vehicle Model')['Energy Consumed (kWh)'].mean().reset_index().sort_values(by='Energy Consumed (kWh)', ascending=False)
    fig_energy_model = px.bar(energy_consumed_model, x='Vehicle Model', y='Energy Consumed (kWh)',
                              title='Énergie consommée par modèle de véhicule',
                              labels={'Energy Consumed (kWh)': 'Énergie consommée (kWh)', 'Vehicle Model': 'Modèle de véhicule'})
    fig_energy_model.update_layout(xaxis_title='Modèle de véhicule',
                                   yaxis_title='Énergie consommée (kWh)',
                                   xaxis_tickangle=-50)
    fig_energy_model.update_traces(marker=dict(line=dict(width=1.5, color='DarkSlateGrey')))


    # repatition des couts selon la l'emplacement la localisation de la charge
    location_cout = px.box(df, x='Charging Station Location', y='Charging Cost (USD)',
                           title='Coût de charge par emplacement de charge',
                           labels={'Charging Station Location': 'Emplacement de charge', 'Charging Cost (USD)': 'Coût de charge (USD)'})
    location_cout.update_layout(xaxis_title='Localiation de charge',
                                 yaxis_title='Coût de charge (USD)',
                                 xaxis=dict(tickangle=-45))
    location_cout.update_traces(marker=dict(line=dict(width=1.5, color='DarkSlateGrey')))

   
    #Est-ce que les durées de charge varient selon les moments.
    time_charging = px.box(df, x='Time of Day', y='Charging Duration (hours)',
                           title='Durée de charge par moment de la journée',
                           labels={'Time of Day': 'Moment de chargement', 'Charging Duration (minutes)': 'Durée de charge (minutes)'})
    time_charging.update_layout(xaxis_title='Heure de la journée',
                                yaxis_title='Durée de charge (minutes)',
                                xaxis=dict(tickformat='%H:%M'))
    time_charging.update_traces(marker=dict(line=dict(width=1.5, color='DarkSlateGrey')))


    fig_3 = px.line(df, x='Charging Start Time', y='Charging Cost (USD)',
                    title='Évolution du coût de charge dans le temps')
    fig_3.update_layout(xaxis_title='Heure de début de charge',
                        yaxis_title='Coût de charge (USD)',
                        xaxis=dict(tickformat='%H:%M'))
    # etat de la charge des vehicules au debut de la semaine
    state_charging_start_week = px.histogram(df, x='Day of Week', y='State of Charge (Start %)',
                                             title="Etat de charge des vehicules au debut de la semaine",
                                             color="Charger Type")
    state_charging_start_week.update_layout(xaxis_title="Jour de la seamine",
                                            yaxis_title="Etat de la charge au début"
                                            )
    state_charging_start_week.update_traces(marker = dict(line=dict(width=2.0, color = 'darkblue')))

    # etat de la charhe à la fin de semaine
    state_charging_end_week = px.histogram(df, x='Day of Week', y='State of Charge (Start %)',
                                            title="Etat de charge des vehicules à la fin de la semaine",
                                             color="Vehicle Model")
    state_charging_end_week.update_layout(xaxis_title="Jour de la seamine",
                                            yaxis_title="Etat de la charge à la fin"
                                            )
    state_charging_end_week.update_traces(marker = dict(line=dict(width=2.0, color = 'darkred')))

    """Distance parcourue par chaque model de vehicule en fonction du type d'uage(comportement d'usage)"""
    type_usage_distance = df.groupby('User Type')['Distance Driven (since last charge) (km)'].mean().reset_index().sort_values(
        by="Distance Driven (since last charge) (km)",
        ascending=True)
    figure_usage_distance = px.bar(type_usage_distance, x="User Type",
                                   y="Distance Driven (since last charge) (km)",
                                   title="Comportement d'usage de chaque voiture en fonctin de la distance parcourue",
                                   color="User Type")
    figure_usage_distance.update_layout(xaxis_title="User Type",
                                        yaxis_title="Distance Parcourue"
                                        )
    figure_usage_distance.update_traces(marker=dict(line=dict(width=2.0, color = 'darkred')))
    
                                             
    return (
        fig_battery,
        charging_rate_cost,
        fig_2,
        fig_energy,
        fig_distance_age,
        fig_energy_model,
        location_cout,
        time_charging,
        fig_3,
        state_charging_start_week,
        state_charging_end_week,
        figure_usage_distance
)

fig_battery, charging_rate_cost, fig_2, fig_energy, fig_distance_age,fig_energy_model,location_cout,time_charging,fig_3, state_charging_start_week,state_charging_end_week, figure_usage_distance = create_figure(df)

app.layout = html.Div([

        html.H1(children='Tutorial for using Dash and Plotly to create an application interactive and dynamic',
                style={'textAlign': 'center', 'color': 'darkblue'}
                ),
        html.Div(children='''Tableau de board pour les charge de véhicules électriques''',
                 style={'textAlign': 'center', 'color': 'darkgreen'}
                 ),

        dcc.Tabs([
               
            dcc.Tab(label='Capacité des batteries',
                    children=[
                           dcc.Graph(figure=fig_battery,
                                    id='battery-capacity')
                            ]
                    ),
            dcc.Tab(label='Coût de charge par type de chargeur',
                    children=[
                           dcc.Graph(figure=fig_2,
                                     id='charging-cost-type')
                            ]
                    ),
            dcc.Tab(label='Énergie consommée par heure de début de charge',
                    children=[
                           dcc.Graph(figure=fig_energy, 
                                    id='energy-consumed-time')
                            ]
                    ),
            dcc.Tab(label='Relation entre l\'âge du véhicule et la distance parcourue',
                    children=[
                           dcc.Graph(figure=fig_distance_age,
                                     id='vehicle-age-distance')
                            ]
                    ),
            dcc.Tab(label='Énergie consommée par modèle de véhicule', 
                    children=[
                        dcc.Graph(figure=fig_energy_model, 
                        id='energy-consumed-model')
                        ]
                    ),
            dcc.Tab(label='Coût de charge par emplacement',
                    children=[
                        dcc.Graph(figure=location_cout, 
                      id='charging-cost-location',
                      style={"color":"#4C8725"}
                      )
                      ]
                    ),
            dcc.Tab(label="État de la charge en semaine",
                children=[
                    dcc.Graph(figure=state_charging_start_week, id="start-week"),
                    dcc.Graph(figure=state_charging_end_week, id="end-week")
                ],style={"color":"#a5a539"}),
            dcc.Tab(label="Comportement d'usage par type d'utilisateur",
                    children=[
                        dcc.Graph(figure=figure_usage_distance, 
                                id="user-usage")]),
        ]),
            html.Div(id='output-container', style={'margin-top': '20px'}),
            html.Div([
                html.Label('Sélectionnez un graphique à afficher :'),
                dcc.Dropdown(
                    id='var-dropdown',
                    options=[{"label": col, 'value': col}
                            for col in df.select_dtypes(include=['float', 'int']).columns if col not in ['Vehicle Model', 'Charger Type', 'Charging Station Location', 'User Type', 'Day of Week', 'Time of Day']
                    ],
                    value='Battery Capacity (kWh)'
                ),
                dcc.Graph(id='selected-graph')
            ], style={'width': '50%', 'margin-bottom': '20px'})
    ])
@app.callback(
    Output('selected-graph', 'figure'),
    Input('var-dropdown', 'value')
)
def update_graph(selected_var):
    fig = px.histogram(df, x=selected_var,nbins=10, title=f"Distribution de {selected_var}")
    fig.update_layout(xaxis_title=selected_var, yaxis_title='Count')
    fig.update_traces(marker=dict(line=dict(width=1.5, color='DarkSlateGrey')))
    # Mettre à jour la couleur de fond du graphique
    fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
    return fig

if __name__ == "__main__":
    logger.info("Application Dash démarrée")
    app.run(debug=True,
                   use_reloader=True,
                   port=8050,
                   host='127.0.0.1')
    logger.info("Visualisation créée avec succès")
