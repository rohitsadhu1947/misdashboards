"""
ICE MIS - Insurance Customer Excellence Management Information System
Comprehensive analytics platform with modern, appealing design
"""

import dash
from dash import dcc, html, Input, Output, State, callback_context
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd

from data_processor import load_sample_data
from analytics import InsuranceAnalytics
from dashboards import create_cxo_dashboard, create_operational_dashboard
from reports import create_addon_report, create_geography_report, create_product_deepdive
from executive_dashboard import create_executive_dashboard
from simple_home import create_simple_home

# Initialize the app
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
    meta_tags=[{'name': 'viewport', 'content': 'width=device-width, initial-scale=1.0'}],
    suppress_callback_exceptions=True
)

app.title = "ICE MIS"

# Load and process data
print("Loading data...")
processor = load_sample_data()
analytics = InsuranceAnalytics(processor.df)
print("Data loaded successfully!")

# Color scheme - professional and clean
COLORS = {
    'primary': '#2563eb',      # Clean blue
    'primary_light': '#60a5fa',
    'secondary': '#7c3aed',
    'accent': '#0ea5e9',
    'success': '#22c55e',      # Clean green
    'warning': '#f59e0b',
    'danger': '#ef4444',       # Clean red
    'info': '#3b82f6',
    'background': '#f8fafc',
    'surface': '#ffffff',
    'text': '#1e293b',
    'text_light': '#64748b',
    'border': '#e2e8f0'
}

# ==================== UTILITY FUNCTIONS ====================

def format_currency(value):
    """Format value as Indian currency"""
    if pd.isna(value) or value == 0:
        return "₹0"
    value = float(value)
    if value >= 10000000:
        return f"₹{value/10000000:.2f}Cr"
    elif value >= 100000:
        return f"₹{value/100000:.2f}L"
    elif value >= 1000:
        return f"₹{value/1000:.2f}K"
    else:
        return f"₹{value:.2f}"

def create_stat_card(title, value, subtitle=None, icon=None, gradient_start=None, gradient_end=None):
    """Create a beautiful stat card with gradient"""
    gradient_start = gradient_start or COLORS['primary']
    gradient_end = gradient_end or COLORS['primary_light']
    
    return html.Div([
        html.Div([
            html.Div([
                html.P(title, className="mb-2", style={
                    'fontSize': '0.875rem',
                    'fontWeight': '600',
                    'color': COLORS['text_light'],
                    'textTransform': 'uppercase',
                    'letterSpacing': '0.5px'
                }),
                html.H2(value, className="mb-1", style={
                    'fontWeight': '700',
                    'color': COLORS['text'],
                    'fontSize': '2rem'
                }),
                html.P(subtitle, className="mb-0", style={
                    'fontSize': '0.8rem',
                    'color': COLORS['text_light']
                }) if subtitle else None,
            ], style={'position': 'relative', 'zIndex': 2}),
            
            # Gradient icon background
            html.Div([
                html.I(className=icon, style={
                    'fontSize': '4rem',
                    'background': f'linear-gradient(135deg, {gradient_start}, {gradient_end})',
                    'WebkitBackgroundClip': 'text',
                    'WebkitTextFillColor': 'transparent',
                    'opacity': 0.15
                })
            ], style={
                'position': 'absolute',
                'right': '1.5rem',
                'top': '50%',
                'transform': 'translateY(-50%)'
            }) if icon else None
        ], style={
            'padding': '1.75rem',
            'background': COLORS['surface'],
            'borderRadius': '16px',
            'boxShadow': '0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03)',
            'transition': 'all 0.3s ease',
            'position': 'relative',
            'overflow': 'hidden',
            'height': '100%'
        }, className="stat-card")
    ], style={'height': '100%'})

# ==================== NAVIGATION ====================

def create_sidebar():
    """Create modern sidebar navigation"""
    return html.Div([
        # Logo/Brand
        html.Div([
            html.Div([
                html.Div(style={
                    'width': '40px',
                    'height': '40px',
                    'borderRadius': '12px',
                    'background': f'linear-gradient(135deg, {COLORS["primary"]}, {COLORS["secondary"]})',
                    'display': 'flex',
                    'alignItems': 'center',
                    'justifyContent': 'center',
                    'marginRight': '12px'
                }, children=[
                    html.I(className="fas fa-chart-line", style={'color': 'white', 'fontSize': '1.2rem'})
                ]),
                html.Div([
                    html.H4("ICE MIS", className="mb-0", style={'fontWeight': '700', 'color': COLORS['text']}),
                    html.P("Insurance Excellence", className="mb-0", style={
                        'fontSize': '0.7rem',
                        'color': COLORS['text_light']
                    })
                ])
            ], style={'display': 'flex', 'alignItems': 'center'})
        ], className="p-4 mb-4"),
        
        # Navigation Menu
        dbc.Nav([
            dbc.NavLink([
                html.I(className="fas fa-home", style={'width': '20px'}),
                html.Span("Home", style={'marginLeft': '12px'})
            ], href="/", active="exact", id="nav-home", className="nav-item-custom"),
            
            dbc.NavLink([
                html.I(className="fas fa-chart-bar", style={'width': '20px'}),
                html.Span("Dashboards", style={'marginLeft': '12px'})
            ], href="/dashboards", active="exact", id="nav-dashboards", className="nav-item-custom"),
            
            dbc.NavLink([
                html.I(className="fas fa-file-alt", style={'width': '20px'}),
                html.Span("Reports", style={'marginLeft': '12px'})
            ], href="/reports", active="exact", id="nav-reports", className="nav-item-custom"),
            
            dbc.NavLink([
                html.I(className="fas fa-brain", style={'width': '20px'}),
                html.Span("Analytics", style={'marginLeft': '12px'})
            ], href="/analytics", active="exact", id="nav-analytics", className="nav-item-custom"),
            
            dbc.NavLink([
                html.I(className="fas fa-bullseye", style={'width': '20px'}),
                html.Span("Performance", style={'marginLeft': '12px'})
            ], href="/performance", active="exact", id="nav-performance", className="nav-item-custom"),
            
            dbc.NavLink([
                html.I(className="fas fa-search", style={'width': '20px'}),
                html.Span("Data Explorer", style={'marginLeft': '12px'})
            ], href="/explorer", active="exact", id="nav-explorer", className="nav-item-custom"),
            
            dbc.NavLink([
                html.I(className="fas fa-download", style={'width': '20px'}),
                html.Span("Export Center", style={'marginLeft': '12px'})
            ], href="/export", active="exact", id="nav-export", className="nav-item-custom"),
            
            html.Div(style={'height': '1px', 'background': COLORS['border'], 'margin': '1rem 0'}),
            
            dbc.NavLink([
                html.I(className="fas fa-cog", style={'width': '20px'}),
                html.Span("Settings", style={'marginLeft': '12px'})
            ], href="/settings", active="exact", id="nav-settings", className="nav-item-custom"),
        ], vertical=True, pills=False, className="px-3")
    ], style={
        'width': '280px',
        'height': '100vh',
        'position': 'fixed',
        'backgroundColor': COLORS['surface'],
        'overflowY': 'auto',
        'boxShadow': '2px 0 10px rgba(0, 0, 0, 0.03)'
    })

# ==================== HOME PAGE ====================

def create_home_page_wrapper():
    """Home page wrapper"""
    
    # Hero with subtitle
    hero = html.Div([
        html.H3("ICE MIS", className="mb-1", style={
            'fontWeight': '700',
            'fontSize': '1.75rem',
            'color': COLORS['text']
        }),
        html.P("Insurance Customer Excellence - Management Information System", className="mb-0", style={
            'fontSize': '0.9rem',
            'color': COLORS['text_light']
        })
    ], style={
        'marginBottom': '1.5rem'
    })
    
    return html.Div([
        hero,
        create_simple_home(processor.df)
    ])

# ==================== PLACEHOLDER PAGES ====================

def create_placeholder_page(title, description, icon, gradient_start, gradient_end):
    """Create beautiful placeholder page"""
    return html.Div([
        html.Div([
            html.Div(style={
                'width': '100px',
                'height': '100px',
                'borderRadius': '25px',
                'background': f'linear-gradient(135deg, {gradient_start}, {gradient_end})',
                'display': 'flex',
                'alignItems': 'center',
                'justifyContent': 'center',
                'margin': '0 auto 2rem',
                'boxShadow': f'0 20px 40px -10px {gradient_start}40'
            }, children=[
                html.I(className=icon, style={'color': 'white', 'fontSize': '3rem'})
            ]),
            html.H2(title, className="mb-3", style={'fontWeight': '700', 'color': COLORS['text']}),
            html.P(description, className="mb-4", style={'color': COLORS['text_light'], 'fontSize': '1.1rem'}),
            html.P("This module is under construction and will be available in the next iteration.", 
                   className="mb-4", style={'color': COLORS['text_light']}),
            dbc.Button([
                html.I(className="fas fa-arrow-left me-2"),
                "Back to Home"
            ], href="/", color="primary", size="lg", style={
                'background': f'linear-gradient(135deg, {COLORS["primary"]}, {COLORS["secondary"]})',
                'border': 'none',
                'borderRadius': '12px',
                'padding': '12px 32px',
                'fontWeight': '600',
                'boxShadow': f'0 10px 20px -5px {COLORS["primary"]}40'
            })
        ], className="text-center", style={'marginTop': '8rem'})
    ])

# ==================== MAIN LAYOUT ====================

app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    
    html.Div([
        create_sidebar(),
        
        html.Div([
            html.Div(id='page-content', style={'padding': '2.5rem', 'maxWidth': '1400px'})
        ], style={
            'marginLeft': '280px',
            'backgroundColor': COLORS['background'],
            'minHeight': '100vh'
        })
    ])
])

# ==================== CALLBACKS ====================

@app.callback(
    Output('report-content', 'children'),
    Input('report-tabs', 'value')
)
def render_report(tab):
    """Render selected report"""
    if tab == 'addon':
        return create_addon_report(processor.df)
    elif tab == 'geography':
        return create_geography_report(processor.df)
    elif tab == 'product':
        return create_product_deepdive(processor.df)
    return html.Div()

@app.callback(
    Output('page-content', 'children'),
    Input('url', 'pathname')
)
def display_page(pathname):
    """Route to different pages"""
    if pathname == '/dashboards':
        # Real business intelligence dashboards
        return html.Div([
            html.H4("Executive Intelligence", style={'fontWeight': '700', 'marginBottom': '1.5rem', 'color': COLORS['text']}),
            create_executive_dashboard(processor.df)
        ])
    
    elif pathname == '/reports':
        # Reports page with multiple report types
        return html.Div([
            html.H4("Reports & Analysis", style={'fontWeight': '700', 'marginBottom': '1.5rem', 'color': COLORS['text']}),
            
            # Report selector tabs
            dcc.Tabs(id='report-tabs', value='addon', children=[
                dcc.Tab(label='Add-on Intelligence', value='addon'),
                dcc.Tab(label='Geography Analysis', value='geography'),
                dcc.Tab(label='Product Deep-Dive', value='product'),
            ], style={'marginBottom': '1.5rem'}),
            
            html.Div(id='report-content')
        ])
    elif pathname == '/analytics':
        return create_placeholder_page(
            "Analytics",
            "Deep insights and predictive analytics",
            "fas fa-brain",
            COLORS['success'],
            '#34d399'
        )
    elif pathname == '/performance':
        return create_placeholder_page(
            "Performance",
            "KPI tracking and performance scorecards",
            "fas fa-bullseye",
            COLORS['warning'],
            '#fbbf24'
        )
    elif pathname == '/explorer':
        return create_placeholder_page(
            "Data Explorer",
            "Interactive data exploration and drill-down",
            "fas fa-search",
            COLORS['secondary'],
            '#a78bfa'
        )
    elif pathname == '/export':
        return create_placeholder_page(
            "Export Center",
            "Export and schedule report deliveries",
            "fas fa-download",
            COLORS['danger'],
            '#f87171'
        )
    elif pathname == '/settings':
        return create_placeholder_page(
            "Settings",
            "System configuration and preferences",
            "fas fa-cog",
            COLORS['text'],
            COLORS['text_light']
        )
    else:
        return create_home_page_wrapper()

# ==================== CUSTOM CSS ====================

app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
            
            * {
                font-family: 'Inter', sans-serif;
            }
            
            body {
                margin: 0;
                padding: 0;
            }
            
            /* Navigation Items */
            .nav-item-custom {
                color: #64748b !important;
                font-weight: 500;
                padding: 0.875rem 1rem !important;
                margin-bottom: 0.5rem;
                border-radius: 12px;
                transition: all 0.2s ease;
                border: none !important;
            }
            
            .nav-item-custom:hover {
                background: linear-gradient(135deg, #f1f5f9, #e2e8f0);
                color: #6366f1 !important;
                transform: translateX(4px);
            }
            
            .nav-item-custom.active {
                background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
                color: white !important;
                box-shadow: 0 4px 12px -2px rgba(99, 102, 241, 0.3);
            }
            
            /* Module Cards Hover */
            .module-card {
                cursor: pointer;
            }
            
            .module-card:hover {
                transform: translateY(-8px);
                box-shadow: 0 20px 40px -10px rgba(0, 0, 0, 0.15) !important;
            }
            
            /* Stat Cards Hover */
            .stat-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 12px 24px -8px rgba(0, 0, 0, 0.15) !important;
            }
            
            /* Smooth Scrollbar */
            ::-webkit-scrollbar {
                width: 8px;
                height: 8px;
            }
            
            ::-webkit-scrollbar-track {
                background: transparent;
            }
            
            ::-webkit-scrollbar-thumb {
                background: #cbd5e1;
                border-radius: 8px;
            }
            
            ::-webkit-scrollbar-thumb:hover {
                background: #94a3b8;
            }
            
            /* Smooth transitions */
            * {
                transition: box-shadow 0.3s ease, transform 0.3s ease;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# ==================== RUN APP ====================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 ICE MIS Starting...")
    print("="*60)
    print("\n📊 Insurance Customer Excellence")
    print("   Management Information System")
    print("\n✨ Modern, clean, appealing interface")
    print("🌐 Open: http://localhost:8050")
    print("\n" + "="*60 + "\n")
    
    app.run_server(debug=True, host='0.0.0.0', port=8050)
