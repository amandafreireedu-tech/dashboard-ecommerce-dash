"""Dashboard de análise de produtos do e-commerce — Dash + Plotly.

Iniciar: python app.py
"""
from pathlib import Path
import os

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / 'ecommerce_estatistica.csv'
df = pd.read_csv(DATA_PATH, encoding='utf-8-sig')

REQUIRED = ['Preço', 'Desconto', 'N_Avaliações', 'Nota', 'Qtd_Vendidos_Cod', 'Material', 'Gênero', 'Temporada']
missing = [column for column in REQUIRED if column not in df.columns]
if missing:
    raise ValueError(f'Colunas necessárias ausentes: {missing}')

for column in ['Preço', 'Desconto', 'N_Avaliações', 'Nota', 'Qtd_Vendidos_Cod']:
    df[column] = pd.to_numeric(df[column], errors='coerce')
for column in ['Material', 'Gênero', 'Temporada']:
    df[column] = df[column].fillna('Não informado').astype(str).str.strip()

def options_for(column):
    return [{'label': item, 'value': item} for item in sorted(df[column].unique())]

COLORS = ['#0E7490', '#0F766E', '#F59E0B', '#6366F1', '#DB2777', '#475569']
CHART_BG = '#FFFFFF'

def finish(fig, x_title=None, y_title=None):
    fig.update_layout(
        template='plotly_white', paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
        font=dict(family='Inter, Segoe UI, Arial, sans-serif', color='#243247'),
        margin=dict(l=40, r=25, t=70, b=50), title=dict(x=0.03, font=dict(size=17)),
        legend_title_text='', hovermode='closest',
    )
    if x_title is not None:
        fig.update_xaxes(title_text=x_title)
    if y_title is not None:
        fig.update_yaxes(title_text=y_title)
    return fig


def figures(data):
    """Cria os sete gráficos do módulo, usando exclusivamente as linhas filtradas."""
    histogram = px.histogram(
        data, x='Desconto', nbins=18, color_discrete_sequence=COLORS,
        title='1. Histograma — distribuição dos descontos',
        labels={'Desconto': 'Desconto (%)'},
    )
    histogram = finish(histogram, 'Desconto (%)', 'Número de produtos')

    scatter = px.scatter(
        data, x='Preço', y='Qtd_Vendidos_Cod', color='Gênero',
        color_discrete_sequence=COLORS, opacity=0.75,
        hover_data={'Nota': ':.1f', 'N_Avaliações': ':.0f'},
        title='2. Dispersão — preço e quantidade vendida',
    )
    scatter = finish(scatter, 'Preço (R$)', 'Quantidade vendida (estimativa da faixa)')

    variables = ['Preço', 'Desconto', 'Nota', 'N_Avaliações', 'Qtd_Vendidos_Cod']
    correlation = data[variables].corr(numeric_only=True)
    heatmap = px.imshow(
        correlation, zmin=-1, zmax=1, color_continuous_scale='RdBu_r',
        text_auto='.2f', aspect='auto',
        title='3. Mapa de calor — correlações entre indicadores',
    )
    heatmap = finish(heatmap, '', '')
    heatmap.update_layout(coloraxis_colorbar_title='r')

    top_materials = data['Material'].value_counts().head(10).sort_values()
    bars = px.bar(
        x=top_materials.values, y=top_materials.index, orientation='h',
        color_discrete_sequence=COLORS,
        title='4. Barras — dez materiais mais frequentes',
    )
    bars = finish(bars, 'Número de produtos', 'Material')

    gender_counts = data['Gênero'].value_counts().reset_index()
    gender_counts.columns = ['Gênero', 'Produtos']
    pie = px.pie(
        gender_counts, names='Gênero', values='Produtos', hole=0.35,
        color_discrete_sequence=COLORS,
        title='5. Pizza — participação por público',
    )
    pie = finish(pie)
    pie.update_traces(textinfo='percent+label', textposition='inside')

    # Gráfico de densidade KDE; scipy é dependência explícita do projeto.
    density = go.Figure()
    prices = data['Preço'].dropna().to_numpy()
    if len(prices) >= 2 and np.ptp(prices) > 0:
        from scipy.stats import gaussian_kde
        values = np.linspace(prices.min(), prices.max(), 200)
        kde = gaussian_kde(prices)
        density.add_trace(go.Scatter(
            x=values, y=kde(values), mode='lines', fill='tozeroy',
            line=dict(color=COLORS[0], width=3), name='Densidade de preço',
        ))
    else:
        density.add_annotation(text='Dados insuficientes para estimar densidade',
                               showarrow=False, x=0.5, y=0.5, xref='paper', yref='paper')
    density.update_layout(title='6. Densidade — distribuição dos preços')
    density = finish(density, 'Preço (R$)', 'Densidade estimada')

    valid = data[['N_Avaliações', 'Qtd_Vendidos_Cod']].dropna()
    regression = go.Figure()
    regression.add_trace(go.Scatter(
        x=valid['N_Avaliações'], y=valid['Qtd_Vendidos_Cod'],
        mode='markers', name='Produtos',
        marker=dict(color=COLORS[0], opacity=0.65, size=8),
    ))
    if len(valid) >= 2 and valid['N_Avaliações'].nunique() > 1:
        slope, intercept = np.polyfit(valid['N_Avaliações'], valid['Qtd_Vendidos_Cod'], 1)
        line_x = np.linspace(valid['N_Avaliações'].min(), valid['N_Avaliações'].max(), 100)
        regression.add_trace(go.Scatter(
            x=line_x, y=slope * line_x + intercept,
            mode='lines', name='Regressão linear',
            line=dict(color=COLORS[2], width=3),
        ))
    regression.update_layout(title='7. Regressão — avaliações e quantidade vendida')
    regression = finish(regression, 'Número de avaliações', 'Quantidade vendida (estimativa da faixa)')

    return [histogram, scatter, heatmap, bars, pie, density, regression]


app = Dash(__name__, title='E-commerce | Painel de Dados', suppress_callback_exceptions=True)
server = app.server  # Servidor WSGI para deploy via Gunicorn


def metric(label, value, suffix=''):
    return html.Div(className='metric', children=[
        html.Span(label, className='metric-label'),
        html.Strong(f'{value}{suffix}', className='metric-value'),
    ])

app.layout = html.Div(className='page', children=[
    html.Header(className='hero', children=[
        html.Div(className='eyebrow', children='PROJETO DE ANÁLISE DE DADOS'),
        html.H1('Painel de E-commerce'),
        html.P('Indicadores e visualizações interativas de produtos, avaliações, preços e vendas.'),
    ]),
    html.Section(className='filters', children=[
        html.Div(children=[html.Label('Público / gênero'),
                           dcc.Dropdown(options=options_for('Gênero'), id='gender', multi=True,
                                        placeholder='Todos os públicos')]),
        html.Div(children=[html.Label('Temporada'),
                           dcc.Dropdown(options=options_for('Temporada'), id='season', multi=True,
                                        placeholder='Todas as temporadas')]),
        html.Div(children=[html.Label('Material'),
                           dcc.Dropdown(options=options_for('Material'), id='material', multi=True,
                                        placeholder='Todos os materiais')]),
    ]),
    html.Section(id='kpis', className='kpis'),
    html.P(id='filter-status', className='status', role='status'),
    dcc.Loading(html.Div(id='charts', className='charts'), type='circle'),
    html.Footer(children=[
        'Fonte: ecommerce_estatistica.csv (base fornecida na atividade). ',
        'As quantidades vendidas representam valores codificados a partir das faixas informadas no conjunto de dados. ',
        'Correlação e regressão não demonstram causalidade.'
    ]),
])

@app.callback(
    Output('kpis', 'children'), Output('filter-status', 'children'), Output('charts', 'children'),
    Input('gender', 'value'), Input('season', 'value'), Input('material', 'value'),
)
def update_dashboard(genders, seasons, materials):
    selected = df.copy()
    for column, choices in [('Gênero', genders), ('Temporada', seasons), ('Material', materials)]:
        if choices:
            selected = selected[selected[column].isin(choices)]
    if selected.empty:
        return [], 'Nenhum produto corresponde aos filtros. Altere a seleção.', []
    count = len(selected)
    mean_price = selected['Preço'].mean()
    mean_rating = selected['Nota'].mean()
    correlation = selected['N_Avaliações'].corr(selected['Qtd_Vendidos_Cod'])
    corr_text = f'{correlation:.2f}' if pd.notna(correlation) else '—'
    cards = [
        metric('Produtos', f'{count:,}'.replace(',', '.')),
        metric('Preço médio', f'R$ {mean_price:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')),
        metric('Nota média', f'{mean_rating:.2f}'.replace('.', ',')),
        metric('Correlação avaliações × vendas', corr_text.replace('.', ',')),
    ]
    plots = [html.Article(className='chart-card', children=[
                dcc.Graph(figure=figure, config={'displaylogo': False, 'responsive': True},
                          style={'height': '420px'})
             ]) for figure in figures(selected)]
    return cards, f'Mostrando {count} de {len(df)} produtos.', plots

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', '8050')))