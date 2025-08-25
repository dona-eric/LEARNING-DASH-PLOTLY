from utils import load_config, load_csv, setup_logging
from dash import Dash, dependencies, Input, Output, dcc,html
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import yaml, os

data_path = os.path.join(os.path.dirname(__file__), '../config/config.yaml')

with open(data_path, 'r') as e:
    config_path = yaml.safe_load(e)

def load_csv(file, delimiter=','):
    config_data = config_path['data'][file]
    return pd.read_csv(config_data['path'])

store = load_csv('stores', delimiter=';')
train = load_csv('train_data', delimiter=';')
print(store)
app = Dash(__name__, suppress_callback_exceptions=True)
server = app.server
app.layout= html.Div([
        html.Img(src="https://github.com/dona-eric/Learning-Quarto-to-create-website/blob/main/images/dtech-africa-logo.png",
                 style={"width":"80px", "height":"100px","margin":"auto"}),
        html.H1(children="DASHBOARD OF SALES STORES",
                style={"color":"#ffdd89", 'text-align':'center', "font-size":32, "font-family":"Arial Black", "letter-spacing":"2px"}
                ),
        html.Br(),
        html.Br(),
        dcc.Tabs([
            dcc.Tab(label="Ventes Totales",
                    children =[
                        html.Div([
            html.H2(children='Ventes Totales', style={"color":"#7b2d9f", "text-align":'center', "font-size":26, "font-family":"Arial"}),
            html.P(id="total-ventes", style={"color":"#ffdd89", "font-size":22, "font-weight":"bold"})])
            ]),
            dcc.Tab(label="Ventes Totales par Magasin",
                    children=[
                        html.Div([
            html.H2(children="Vente Par Magasin", style={"color":"#7b2d9f", "text-align":'center', "font-size":26, "font-family":"Arial"}),
            dcc.Graph(id="sales-per-store")
                    ])
                    ]),
            dcc.Tab(label="Ventes par des magasins à une date",
                    children=[
                        html.Div([
                             html.H2(children="Ventes par Magasin à cette date", style={"color":"#7b2d9f", "text-align":'center', "font-size":26, "font-family":"Arial"}),
                             dcc.Dropdown(id="date-dropdown",
                                          options=[{"label":str(date), 'value':date}
                                                   for date in train['Date'].unique()],
                                                   value=train['Date'].unique()[0],
                                                   style={"background-color":"#f3e6fa", "color":"#7b2d9f", "font-size":18}
                                        ),
                                        dcc.Graph(id='sales-store-date')
                                ])
                            ]),
            dcc.Tab(label="Type de Magasin",
                    children=[
                         html.Div([
                             html.H2(children="Type de Magasin", style={"color":"#7b2d9f", "text-align":'center', "font-size":26, "font-family":"Arial"}),
                             dcc.Graph(id='type-store'),
                             ]),
                    ])
        ]),
        html.Div([
            html.H2(children="Ventes éffectuées pendant les vacances ou non", style={"color":"#7b2d9f", "text-align":'center', "font-size":26, "font-family":"Arial"}),
            dcc.Dropdown(
                id='date-dropdown',
                style={"background-color":"#f3e6fa", "color":"#7b2d9f", "font-size":18}
            ),
            dcc.Graph(id='sale-holi'),
                ]),
        html.I("Copyright Dtech-Africa", style={"color":"#ffdd89", "font-size":18, "font-style":"italic"})
        ], style={"font-size":22, "background": "linear-gradient(180deg, #7b2d9f, #ffdd89)", "text-align":"center", "color":"#0a010e", "min-height":"100vh", "padding":"20px"})
        


"""Ventes effectuée penddant les vacances ou noon"""

@app.callback(
    Output(component_id='sale-holi', component_property='figure'),
    [Input(component_id='date-dropdown', component_property='value')]
)
def sales_holidays(_):
    ventes_holidays = train.groupby('IsHoliday')['Weekly_Sales'].agg('mean').reset_index().sort_values(ascending=False, by="Weekly_Sales")
    figure = go.Figure(data=[
        go.Bar(
        x = ventes_holidays['IsHoliday'],
        y = ventes_holidays["Weekly_Sales"],
        text=ventes_holidays['Weekly_Sales'],
        textposition="outside",
        textangle=360,
        marker_color= ['indianred', "crimson"]
        )]
    )
    figure.update_layout(
        title="Ventes en Vacances",
        xaxis_title="IsHolidays",
        yaxis_title="Ventes",
        template = "plotly_white"
    )
    return figure

"""total des ventes"""
@app.callback(
    Output(component_id='total-ventes', component_property='children'),
    [Input(component_id='date-dropdown', component_property='value')]
)

def update_ventes_totale(_):
    total_ventes = train['Weekly_Sales'].sum()
    return f"Ventes totales:{total_ventes:.4f}"


"""Total des ventes par magasin"""
@app.callback(
    Output(component_id="sales-per-store", component_property='figure'),
    [Input(component_id="date-dropdown", component_property='value')]
)
def update_sales_per_store(date):
    sale_store = train.groupby('Store')['Weekly_Sales'].sum().reset_index().sort_values(ascending=True, by='Weekly_Sales')
    figure = go.Figure(data = [
        go.Bar(
        x =sale_store["Store"],
        y = sale_store['Weekly_Sales'],
        text=sale_store["Weekly_Sales"],
        marker_color = 'indianred',
        textposition = 'outside')]
    )
    figure.update_layout(
        title="Vente par Magasin",
        xaxis_title="Store",
        yaxis_title="Ventes",
        template='plotly_dark')
    return figure


"""Vntes éffectuées par les magasin à une date précise"""
@app.callback(
    Output(component_id="sales-store-date", component_property='figure'),
    Input(component_id='date-dropdown', component_property='value')
)

def update_sale_store_date(date):
    sales_date = train[train['Date']==date].groupby('Store')['Weekly_Sales'].sum().reset_index()
    fig = go.Figure(data=[
        go.Bar(
            x = sales_date['Store'],
            y= sales_date['Weekly_Sales'],
            text=sales_date["Weekly_Sales"],
            marker_color = 'indianred',
            textposition = 'outside'
            )]
    )
    fig.update_layout(
        title=f"Vente par Magasin à la date {date}",
        xaxis_title="Store",
        yaxis_title="Sales",
        template='plotly_dark')
    return fig

"""Type de magasin"""
@app.callback(
    Output(component_id='type-store', component_property='figure'),
    [Input(component_id='date-dropdown', component_property='value')]
)
def type_store(type):
    store_type = store['Type'].value_counts().reset_index()
    store_type.columns = ['Type', 'Count']
    fig = px.pie(data_frame=store_type, 
                values='Count', names='Type',
                title="Répartition des magasins par type")
    fig.update_traces(textinfo='percent+label')
    fig.update_layout(template="plotly_dark")
    return fig


if __name__=="__main__":
    app.run(
        #debug=True,
        host='0.0.0.0',
        port="8050"
        #use_reloader = True
    )




































