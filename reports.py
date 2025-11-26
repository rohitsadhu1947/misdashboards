"""
Reports Module - Real business intelligence reports
"""

import plotly.graph_objects as go
import plotly.express as px
from dash import html, dcc
import dash_bootstrap_components as dbc
import pandas as pd
from advanced_analytics import AdvancedInsuranceAnalytics

COLORS = {
    'primary': '#2563eb',
    'success': '#22c55e',
    'warning': '#f59e0b',
    'danger': '#ef4444',
    'info': '#3b82f6',
    'surface': '#ffffff',
    'text': '#1e293b',
    'text_light': '#64748b',
    'border': '#e2e8f0'
}

def format_currency(value):
    if pd.isna(value) or value == 0:
        return "₹0"
    value = float(value)
    if value >= 10000000:
        return f"₹{value/10000000:.2f}Cr"
    elif value >= 100000:
        return f"₹{value/100000:.2f}L"
    else:
        return f"₹{value/1000:.2f}K"

# ==================== ADD-ON INTELLIGENCE REPORT ====================

def create_addon_report(df):
    """Add-on penetration and revenue impact analysis"""
    analytics = AdvancedInsuranceAnalytics(df)
    addon_data = analytics.get_addon_analysis()
    
    if len(addon_data) == 0:
        return html.Div("No add-on data available")
    
    # Sort by penetration
    addon_data = addon_data.sort_values('penetration', ascending=False)
    
    # Penetration chart
    penetration_fig = go.Figure(data=[go.Bar(
        y=addon_data['addon'],
        x=addon_data['penetration'],
        orientation='h',
        marker=dict(color=COLORS['primary']),
        text=addon_data['penetration'].apply(lambda x: f"{x:.1f}%"),
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Penetration: %{x:.1f}%<br>Count: %{customdata}<extra></extra>',
        customdata=addon_data['count']
    )])
    penetration_fig.update_layout(
        template='plotly_white',
        margin=dict(l=180, r=80, t=20, b=50),
        height=400,
        xaxis=dict(title='Penetration %', showgrid=True, gridcolor='#f1f5f9'),
        yaxis=dict(title='', tickfont=dict(size=11))
    )
    
    # Revenue uplift chart
    uplift_fig = go.Figure(data=[go.Bar(
        y=addon_data['addon'],
        x=addon_data['uplift'],
        orientation='h',
        marker=dict(color=COLORS['success']),
        text=addon_data['uplift'].apply(lambda x: format_currency(x)),
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Uplift: ₹%{x:,.0f}<extra></extra>'
    )])
    uplift_fig.update_layout(
        template='plotly_white',
        margin=dict(l=180, r=100, t=20, b=50),
        height=400,
        xaxis=dict(title='Premium Uplift (₹)', showgrid=True, gridcolor='#f1f5f9'),
        yaxis=dict(title='', tickfont=dict(size=11))
    )
    
    # Top insights
    top_addon = addon_data.iloc[0]
    low_addon = addon_data.iloc[-1]
    
    insights = [
        {
            'title': f"Top Add-on: {top_addon['addon']}",
            'value': f"{top_addon['penetration']:.1f}%",
            'subtitle': f"{int(top_addon['count'])} policies",
            'color': COLORS['success']
        },
        {
            'title': 'Highest Uplift',
            'value': format_currency(addon_data['uplift'].max()),
            'subtitle': addon_data.loc[addon_data['uplift'].idxmax(), 'addon'],
            'color': COLORS['primary']
        },
        {
            'title': 'Opportunity',
            'value': f"{low_addon['penetration']:.1f}%",
            'subtitle': f"Push {low_addon['addon']}",
            'color': COLORS['warning']
        }
    ]
    
    return html.Div([
        html.H4("Add-on Intelligence", style={'fontWeight': '700', 'marginBottom': '1.5rem'}),
        
        # KPI Cards
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.P(insight['title'], style={'fontSize': '0.85rem', 'color': COLORS['text_light'], 'marginBottom': '0.5rem'}),
                    html.H3(insight['value'], style={'fontWeight': '700', 'color': insight['color'], 'marginBottom': '0.25rem'}),
                    html.P(insight['subtitle'], style={'fontSize': '0.8rem', 'color': COLORS['text_light']})
                ], style={
                    'padding': '1.5rem',
                    'background': COLORS['surface'],
                    'borderRadius': '8px',
                    'border': f'1px solid {COLORS["border"]}'
                })
            ], width=12, md=4, className="mb-3")
            for insight in insights
        ]),
        
        # Charts
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H6("Add-on Penetration Rate", style={'fontWeight': '600', 'marginBottom': '1rem'}),
                    dcc.Graph(figure=penetration_fig, config={'displayModeBar': False})
                ], style={
                    'padding': '1.5rem',
                    'background': COLORS['surface'],
                    'borderRadius': '8px',
                    'border': f'1px solid {COLORS["border"]}'
                })
            ], width=12, lg=6, className="mb-3"),
            
            dbc.Col([
                html.Div([
                    html.H6("Premium Uplift Impact", style={'fontWeight': '600', 'marginBottom': '1rem'}),
                    dcc.Graph(figure=uplift_fig, config={'displayModeBar': False})
                ], style={
                    'padding': '1.5rem',
                    'background': COLORS['surface'],
                    'borderRadius': '8px',
                    'border': f'1px solid {COLORS["border"]}'
                })
            ], width=12, lg=6, className="mb-3"),
        ])
    ])

# ==================== GEOGRAPHY REPORT ====================

def create_geography_report(df):
    """State and territory performance analysis"""
    analytics = AdvancedInsuranceAnalytics(df)
    state_data = analytics.get_state_performance()
    
    if len(state_data) == 0:
        return html.Div("No geographic data available")
    
    # Top 10 states
    top_states = state_data.head(10)
    
    # State revenue chart
    state_fig = go.Figure(data=[go.Bar(
        y=top_states['state'],
        x=top_states['total_premium'],
        orientation='h',
        marker=dict(color=COLORS['info']),
        text=top_states['total_premium'].apply(lambda x: format_currency(x)),
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>Premium: ₹%{x:,.0f}<br>Policies: %{customdata}<extra></extra>',
        customdata=top_states['policy_count']
    )])
    state_fig.update_layout(
        template='plotly_white',
        margin=dict(l=120, r=100, t=20, b=50),
        height=450,
        xaxis=dict(title='Total Premium (₹)', showgrid=True, gridcolor='#f1f5f9', tickformat=',.0s'),
        yaxis=dict(title='', tickfont=dict(size=11))
    )
    
    # Commission ratio by state
    commission_fig = go.Figure(data=[go.Scatter(
        x=top_states['state'],
        y=top_states['commission_ratio'],
        mode='lines+markers',
        line=dict(color=COLORS['success'], width=3),
        marker=dict(size=10),
        text=top_states['commission_ratio'].apply(lambda x: f"{x:.2f}%"),
        textposition='top center',
        hovertemplate='<b>%{x}</b><br>Margin: %{y:.2f}%<extra></extra>'
    )])
    commission_fig.update_layout(
        template='plotly_white',
        margin=dict(l=60, r=30, t=40, b=80),
        height=300,
        xaxis=dict(title='', tickangle=-45, tickfont=dict(size=10)),
        yaxis=dict(title='Commission %', showgrid=True, gridcolor='#f1f5f9')
    )
    
    # Summary stats
    total_states = len(state_data)
    top_state = state_data.iloc[0]
    avg_policies_per_state = state_data['policy_count'].mean()
    
    return html.Div([
        html.H4("Geographic Intelligence", style={'fontWeight': '700', 'marginBottom': '1.5rem'}),
        
        # Summary cards
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.P("Active States", style={'fontSize': '0.85rem', 'color': COLORS['text_light'], 'marginBottom': '0.5rem'}),
                    html.H3(str(total_states), style={'fontWeight': '700', 'color': COLORS['primary']}),
                ], style={'padding': '1.5rem', 'background': COLORS['surface'], 'borderRadius': '8px', 'border': f'1px solid {COLORS["border"]}'})
            ], width=6, md=3, className="mb-3"),
            
            dbc.Col([
                html.Div([
                    html.P("Top State", style={'fontSize': '0.85rem', 'color': COLORS['text_light'], 'marginBottom': '0.5rem'}),
                    html.H4(top_state['state'], style={'fontWeight': '700', 'color': COLORS['success'], 'fontSize': '1.3rem'}),
                    html.P(format_currency(top_state['total_premium']), style={'fontSize': '0.8rem', 'color': COLORS['text_light']})
                ], style={'padding': '1.5rem', 'background': COLORS['surface'], 'borderRadius': '8px', 'border': f'1px solid {COLORS["border"]}'})
            ], width=6, md=3, className="mb-3"),
            
            dbc.Col([
                html.Div([
                    html.P("Avg Policies/State", style={'fontSize': '0.85rem', 'color': COLORS['text_light'], 'marginBottom': '0.5rem'}),
                    html.H3(f"{int(avg_policies_per_state):,}", style={'fontWeight': '700', 'color': COLORS['info']}),
                ], style={'padding': '1.5rem', 'background': COLORS['surface'], 'borderRadius': '8px', 'border': f'1px solid {COLORS["border"]}'})
            ], width=6, md=3, className="mb-3"),
            
            dbc.Col([
                html.Div([
                    html.P("Avg Commission", style={'fontSize': '0.85rem', 'color': COLORS['text_light'], 'marginBottom': '0.5rem'}),
                    html.H3(f"{state_data['commission_ratio'].mean():.2f}%", style={'fontWeight': '700', 'color': COLORS['warning']}),
                ], style={'padding': '1.5rem', 'background': COLORS['surface'], 'borderRadius': '8px', 'border': f'1px solid {COLORS["border"]}'})
            ], width=6, md=3, className="mb-3"),
        ]),
        
        # Charts
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H6("Top 10 States by Revenue", style={'fontWeight': '600', 'marginBottom': '1rem'}),
                    dcc.Graph(figure=state_fig, config={'displayModeBar': False})
                ], style={'padding': '1.5rem', 'background': COLORS['surface'], 'borderRadius': '8px', 'border': f'1px solid {COLORS["border"]}'})
            ], width=12, lg=7, className="mb-3"),
            
            dbc.Col([
                html.Div([
                    html.H6("Commission Margin by State", style={'fontWeight': '600', 'marginBottom': '1rem'}),
                    dcc.Graph(figure=commission_fig, config={'displayModeBar': False})
                ], style={'padding': '1.5rem', 'background': COLORS['surface'], 'borderRadius': '8px', 'border': f'1px solid {COLORS["border"]}'})
            ], width=12, lg=5, className="mb-3"),
        ])
    ])

# ==================== PRODUCT DEEP DIVE ====================

def create_product_deepdive(df):
    """Detailed product performance analysis"""
    analytics = AdvancedInsuranceAnalytics(df)
    
    # Product performance
    product_perf = df.groupby('product').agg({
        'premium_amount': ['sum', 'mean', 'count'],
        'payin_commission': 'sum'
    }).round(2)
    product_perf.columns = ['total_premium', 'avg_premium', 'policies', 'commission']
    product_perf['commission_pct'] = (product_perf['commission'] / product_perf['total_premium'] * 100).round(2)
    product_perf = product_perf.sort_values('total_premium', ascending=False).reset_index()
    
    # Product revenue pie
    product_pie = go.Figure(data=[go.Pie(
        labels=product_perf['product'],
        values=product_perf['total_premium'],
        hole=0.5,
        marker=dict(colors=['#2563eb', '#7c3aed', '#0ea5e9', '#22c55e', '#f59e0b', '#ef4444', '#3b82f6']),
        textinfo='label+percent',
        hovertemplate='<b>%{label}</b><br>₹%{value:,.0f}<br>%{percent}<extra></extra>'
    )])
    product_pie.update_layout(
        template='plotly_white',
        margin=dict(l=20, r=20, t=20, b=20),
        height=350,
        showlegend=True,
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.05, font=dict(size=10))
    )
    
    # Product table
    product_table = html.Div([
        html.Table([
            html.Thead(html.Tr([
                html.Th("Product", style={'textAlign': 'left', 'padding': '12px', 'borderBottom': f'2px solid {COLORS["border"]}'}),
                html.Th("Premium", style={'textAlign': 'right', 'padding': '12px', 'borderBottom': f'2px solid {COLORS["border"]}'}),
                html.Th("Policies", style={'textAlign': 'right', 'padding': '12px', 'borderBottom': f'2px solid {COLORS["border"]}'}),
                html.Th("Avg Premium", style={'textAlign': 'right', 'padding': '12px', 'borderBottom': f'2px solid {COLORS["border"]}'}),
                html.Th("Commission %", style={'textAlign': 'right', 'padding': '12px', 'borderBottom': f'2px solid {COLORS["border"]}'}),
            ])),
            html.Tbody([
                html.Tr([
                    html.Td(row['product'], style={'padding': '12px', 'borderBottom': f'1px solid {COLORS["border"]}'}),
                    html.Td(format_currency(row['total_premium']), style={'textAlign': 'right', 'padding': '12px', 'borderBottom': f'1px solid {COLORS["border"]}', 'fontWeight': '600'}),
                    html.Td(f"{int(row['policies']):,}", style={'textAlign': 'right', 'padding': '12px', 'borderBottom': f'1px solid {COLORS["border"]}'}),
                    html.Td(format_currency(row['avg_premium']), style={'textAlign': 'right', 'padding': '12px', 'borderBottom': f'1px solid {COLORS["border"]}'}),
                    html.Td(f"{row['commission_pct']:.2f}%", style={'textAlign': 'right', 'padding': '12px', 'borderBottom': f'1px solid {COLORS["border"]}', 'color': COLORS['success']}),
                ]) for _, row in product_perf.iterrows()
            ])
        ], style={'width': '100%', 'borderCollapse': 'collapse'})
    ])
    
    return html.Div([
        html.H4("Product Performance Deep-Dive", style={'fontWeight': '700', 'marginBottom': '1.5rem'}),
        
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H6("Revenue Distribution", style={'fontWeight': '600', 'marginBottom': '1rem'}),
                    dcc.Graph(figure=product_pie, config={'displayModeBar': False})
                ], style={'padding': '1.5rem', 'background': COLORS['surface'], 'borderRadius': '8px', 'border': f'1px solid {COLORS["border"]}'})
            ], width=12, lg=5, className="mb-3"),
            
            dbc.Col([
                html.Div([
                    html.H6("Detailed Performance", style={'fontWeight': '600', 'marginBottom': '1rem'}),
                    product_table
                ], style={'padding': '1.5rem', 'background': COLORS['surface'], 'borderRadius': '8px', 'border': f'1px solid {COLORS["border"]}'})
            ], width=12, lg=7, className="mb-3"),
        ])
    ])

