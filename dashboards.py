"""
Dashboards Module for ICE MIS - World Class Edition
Professional dashboards with date filtering and comparative analysis
"""

import plotly.graph_objects as go
import plotly.express as px
from dash import html, dcc
import dash_bootstrap_components as dbc
import pandas as pd
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

COLORS = {
    'primary': '#2563eb',
    'primary_light': '#60a5fa',
    'secondary': '#7c3aed',
    'accent': '#0ea5e9',
    'success': '#22c55e',
    'warning': '#f59e0b',
    'danger': '#ef4444',
    'info': '#3b82f6',
    'background': '#f8fafc',
    'surface': '#ffffff',
    'text': '#1e293b',
    'text_light': '#64748b',
    'border': '#e2e8f0'
}

def format_currency(value):
    """Format as Indian currency"""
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

def get_date_range(period_type):
    """Get date range for different period types"""
    today = datetime.now().date()
    
    if period_type == 'current_month':
        start = today.replace(day=1)
        end = today
        return start, end, 'Current Month'
    
    elif period_type == 'last_month':
        first = today.replace(day=1)
        start = (first - timedelta(days=1)).replace(day=1)
        end = first - timedelta(days=1)
        return start, end, 'Last Month'
    
    elif period_type == 'current_quarter':
        quarter = (today.month - 1) // 3 + 1
        start = datetime(today.year, 3 * quarter - 2, 1).date()
        end = today
        return start, end, f'Q{quarter} {today.year}'
    
    elif period_type == 'last_quarter':
        quarter = (today.month - 1) // 3
        if quarter == 0:
            quarter = 4
            year = today.year - 1
        else:
            year = today.year
        start = datetime(year, 3 * quarter - 2, 1).date()
        # Last day of quarter
        if quarter == 4:
            end = datetime(year, 12, 31).date()
        else:
            end = datetime(year, 3 * quarter + 1, 1).date() - timedelta(days=1)
        return start, end, f'Q{quarter} {year}'
    
    elif period_type == 'ytd':
        start = datetime(today.year, 1, 1).date()
        end = today
        return start, end, f'YTD {today.year}'
    
    elif period_type == 'last_year':
        start = datetime(today.year - 1, 1, 1).date()
        end = datetime(today.year - 1, 12, 31).date()
        return start, end, str(today.year - 1)
    
    else:  # All time
        return None, None, 'All Time'

def filter_data_by_date(df, start_date, end_date):
    """Filter dataframe by date range"""
    if start_date is None or end_date is None:
        return df
    
    if 'sold_at' not in df.columns:
        return df
    
    df_filtered = df.copy()
    df_filtered['sold_at'] = pd.to_datetime(df_filtered['sold_at'])
    
    return df_filtered[
        (df_filtered['sold_at'].dt.date >= start_date) & 
        (df_filtered['sold_at'].dt.date <= end_date)
    ]

def calculate_comparison(current_value, period_type, df):
    """Calculate comparison metrics"""
    if period_type in ['current_month', 'last_month']:
        comp_type = 'MoM'
        # Get previous month data
        start, end, _ = get_date_range('last_month')
        prev_df = filter_data_by_date(df, start, end)
        prev_value = prev_df['premium_amount'].sum() if 'premium_amount' in prev_df.columns else 0
        
    elif period_type in ['current_quarter', 'last_quarter']:
        comp_type = 'QoQ'
        start, end, _ = get_date_range('last_quarter')
        prev_df = filter_data_by_date(df, start, end)
        prev_value = prev_df['premium_amount'].sum() if 'premium_amount' in prev_df.columns else 0
        
    elif period_type == 'ytd':
        comp_type = 'YoY'
        start, end, _ = get_date_range('last_year')
        prev_df = filter_data_by_date(df, start, end)
        prev_value = prev_df['premium_amount'].sum() if 'premium_amount' in prev_df.columns else 0
    else:
        return None, None, None
    
    if prev_value > 0:
        change = ((current_value - prev_value) / prev_value) * 100
    else:
        change = 0
    
    return comp_type, change, prev_value

def create_date_filter_panel():
    """Create date filter panel with preset options"""
    return html.Div([
        html.Div([
            html.Div([
                html.I(className="fas fa-calendar-alt", style={'marginRight': '8px', 'color': COLORS['primary']}),
                html.Span("Date Range", style={'fontWeight': '600', 'fontSize': '0.9rem'})
            ], style={'marginBottom': '1rem'}),
            
            dbc.ButtonGroup([
                dbc.Button("Current Month", id="filter-current-month", size="sm", outline=True, color="primary", n_clicks=0),
                dbc.Button("Last Month", id="filter-last-month", size="sm", outline=True, color="primary", n_clicks=0),
                dbc.Button("Current Quarter", id="filter-current-quarter", size="sm", outline=True, color="primary", n_clicks=0),
                dbc.Button("Last Quarter", id="filter-last-quarter", size="sm", outline=True, color="primary", n_clicks=0),
                dbc.Button("YTD", id="filter-ytd", size="sm", outline=True, color="primary", n_clicks=0),
                dbc.Button("All Time", id="filter-all-time", size="sm", color="primary", n_clicks=0),
            ], className="mb-2", style={'width': '100%'}),
            
            dcc.Store(id='selected-period', data='all_time'),
            dcc.Store(id='filtered-data-trigger', data=0)
        ], style={
            'padding': '1rem',
            'background': COLORS['surface'],
            'borderRadius': '8px',
            'border': f'1px solid {COLORS["border"]}',
            'marginBottom': '1.5rem'
        })
    ])

def create_kpi_card(label, value, change=None, comp_type=None, color=COLORS['primary']):
    """Create KPI card with comparison"""
    return html.Div([
        html.Div([
            html.P(label, style={
                'fontSize': '0.875rem',
                'color': COLORS['text'],
                'marginBottom': '0.75rem',
                'fontWeight': '600'
            }),
            html.H2(value, style={
                'fontSize': '2rem',
                'fontWeight': '700',
                'color': COLORS['text'],
                'marginBottom': '0.5rem'
            }),
            html.Div([
                html.Span(
                    f"{'↑' if change > 0 else '↓'} {abs(change):.1f}%",
                    style={
                        'fontSize': '0.9rem',
                        'color': COLORS['success'] if change > 0 else COLORS['danger'],
                        'fontWeight': '600',
                        'marginRight': '6px'
                    }
                ) if change is not None else None,
                html.Span(comp_type, style={
                    'fontSize': '0.8rem',
                    'color': COLORS['text_light']
                }) if comp_type else None
            ]) if change is not None else None
        ], style={'padding': '1.5rem'})
    ], style={
        'background': COLORS['surface'],
        'borderRadius': '8px',
        'border': f'1px solid {COLORS["border"]}',
        'height': '100%'
    })

def create_chart_container(title, figure):
    """Create chart container"""
    return html.Div([
        html.H6(title, style={
            'fontSize': '0.95rem',
            'fontWeight': '600',
            'color': COLORS['text'],
            'marginBottom': '1rem'
        }),
        dcc.Graph(
            figure=figure,
            config={'displayModeBar': False, 'staticPlot': False},
            style={'height': '100%'}
        )
    ], style={
        'padding': '1.5rem',
        'background': COLORS['surface'],
        'borderRadius': '8px',
        'border': f'1px solid {COLORS["border"]}',
        'height': '100%'
    })

def create_insight_card(insights):
    """Create insights panel"""
    icon_map = {
        'positive': ('fa-check-circle', COLORS['success']),
        'warning': ('fa-exclamation-triangle', COLORS['warning']),
        'danger': ('fa-times-circle', COLORS['danger']),
        'info': ('fa-info-circle', COLORS['info'])
    }
    
    insight_items = []
    for insight in insights:
        icon, color = icon_map.get(insight['type'], ('fa-info-circle', COLORS['info']))
        
        insight_items.append(
            html.Div([
                html.Div([
                    html.I(className=f"fas {icon}", style={
                        'fontSize': '1.25rem',
                        'color': color,
                        'marginBottom': '0.75rem'
                    }),
                    html.H6(insight['title'], style={
                        'fontWeight': '600',
                        'fontSize': '0.95rem',
                        'marginBottom': '0.5rem',
                        'color': COLORS['text']
                    }),
                    html.P(insight['description'], style={
                        'fontSize': '0.85rem',
                        'color': COLORS['text_light'],
                        'marginBottom': '0.75rem',
                        'lineHeight': '1.5'
                    }),
                    html.Div([
                        html.Span("→ ", style={'color': color, 'fontWeight': '700'}),
                        html.Span(insight['action'], style={
                            'fontSize': '0.85rem',
                            'color': COLORS['text'],
                            'fontWeight': '500'
                        })
                    ])
                ], style={
                    'padding': '1.25rem',
                    'background': f'{color}08',
                    'borderRadius': '10px',
                    'borderLeft': f'3px solid {color}'
                })
            ], style={'marginBottom': '1rem'})
        )
    
    return html.Div([
        html.H5("Key Insights", style={
            'fontWeight': '700',
            'marginBottom': '1.5rem',
            'color': COLORS['text'],
            'fontSize': '1.1rem'
        }),
        html.Div(insight_items)
    ], style={
        'background': COLORS['surface'],
        'padding': '1.5rem',
        'borderRadius': '8px',
        'border': f'1px solid {COLORS["border"]}',
        'height': '100%',
        'overflowY': 'auto',
        'maxHeight': '700px'
    })

# ==================== EXECUTIVE DASHBOARD ====================

def create_cxo_dashboard(df, analytics, period_type='all_time'):
    """Executive dashboard with date filtering"""
    
    # Filter data
    start_date, end_date, period_label = get_date_range(period_type)
    filtered_df = filter_data_by_date(df, start_date, end_date)
    
    # Calculate metrics
    total_premium = filtered_df['premium_amount'].sum() if 'premium_amount' in filtered_df.columns else 0
    total_policies = len(filtered_df)
    total_commission = filtered_df['payin_commission'].sum() if 'payin_commission' in filtered_df.columns else 0
    avg_premium = filtered_df['premium_amount'].mean() if 'premium_amount' in filtered_df.columns else 0
    
    # Calculate comparisons
    comp_type, premium_change, prev_premium = calculate_comparison(total_premium, period_type, df)
    
    # Commission ratio
    commission_ratio = (total_commission / total_premium * 100) if total_premium > 0 else 0
    
    # Product count
    unique_products = filtered_df['product'].nunique() if 'product' in filtered_df.columns else 0
    
    # Revenue trend chart - FIXED
    if 'sold_at' in filtered_df.columns and len(filtered_df) > 0:
        filtered_df_copy = filtered_df.copy()
        filtered_df_copy['sale_month'] = pd.to_datetime(filtered_df_copy['sold_at']).dt.to_period('M')
        monthly_data = filtered_df_copy.groupby('sale_month').agg({
            'premium_amount': 'sum'
        }).reset_index()
        monthly_data['sale_month'] = monthly_data['sale_month'].astype(str)
        
        revenue_fig = go.Figure()
        revenue_fig.add_trace(go.Scatter(
            x=monthly_data['sale_month'],
            y=monthly_data['premium_amount'],
            mode='lines',
            line=dict(color=COLORS['primary'], width=2.5),
            fill='tozeroy',
            fillcolor=f'rgba(37, 99, 235, 0.06)',
            hovertemplate='<b>%{x}</b><br>₹%{y:,.0f}<extra></extra>'
        ))
        revenue_fig.update_layout(
            template='plotly_white',
            margin=dict(l=60, r=30, t=10, b=50),
            height=280,
            showlegend=False,
            xaxis=dict(
                showgrid=False,
                title='',
                tickfont=dict(size=10)
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#f1f5f9',
                title='Premium (₹)',
                tickformat=',.0s',
                titlefont=dict(size=11),
                tickfont=dict(size=10)
            ),
            hoverlabel=dict(
                bgcolor="white",
                font_size=12,
                font_family="Inter"
            )
        )
    else:
        revenue_fig = go.Figure()
        revenue_fig.add_annotation(text="No data for selected period", showarrow=False)
    
    # Product distribution
    if 'product' in filtered_df.columns and len(filtered_df) > 0:
        product_data = filtered_df.groupby('product')['premium_amount'].sum().sort_values(ascending=False).head(6)
        colors_list = ['#2563eb', '#7c3aed', '#0ea5e9', '#22c55e', '#f59e0b', '#ef4444']
        
        product_fig = go.Figure(data=[go.Pie(
            labels=product_data.index,
            values=product_data.values,
            hole=0.6,
            marker=dict(colors=colors_list),
            textinfo='none',
            hovertemplate='<b>%{label}</b><br>₹%{value:,.0f}<br>%{percent}<extra></extra>'
        )])
        product_fig.update_layout(
            template='plotly_white',
            margin=dict(l=20, r=20, t=10, b=10),
            height=280,
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="middle",
                y=0.5,
                xanchor="left",
                x=1.02,
                font=dict(size=10)
            ),
            hoverlabel=dict(
                bgcolor="white",
                font_size=12
            )
        )
    else:
        product_fig = go.Figure()
        product_fig.add_annotation(text="No data", showarrow=False)
    
    # Top insurers - FIXED OVERLAY ISSUE
    if 'company_name' in filtered_df.columns and len(filtered_df) > 0:
        insurers = filtered_df.groupby('company_name')['premium_amount'].sum().sort_values(ascending=False).head(6)
        
        insurer_fig = go.Figure(data=[go.Bar(
            y=insurers.index,
            x=insurers.values,
            orientation='h',
            marker=dict(color=COLORS['primary']),
            hovertemplate='<b>%{y}</b><br>₹%{x:,.0f}<extra></extra>',
            text=insurers.values,
            texttemplate='%{text:,.0s}',
            textposition='outside',
            textfont=dict(size=10)
        )])
        insurer_fig.update_layout(
            template='plotly_white',
            margin=dict(l=160, r=80, t=10, b=50),
            height=280,
            showlegend=False,
            xaxis=dict(
                showgrid=True,
                gridcolor='#f1f5f9',
                title='Revenue (₹)',
                tickformat=',.0s',
                titlefont=dict(size=11),
                tickfont=dict(size=10)
            ),
            yaxis=dict(
                showgrid=False,
                title='',
                tickfont=dict(size=11)
            ),
            hoverlabel=dict(
                bgcolor="white",
                font_size=12
            ),
            bargap=0.3
        )
    else:
        insurer_fig = go.Figure()
        insurer_fig.add_annotation(text="No data", showarrow=False)
    
    # Generate insights
    insights = []
    if comp_type and premium_change:
        if premium_change > 10:
            insights.append({
                'type': 'positive',
                'title': f'Strong Growth ({comp_type})',
                'description': f'Premium increased by {premium_change:.1f}% compared to previous period.',
                'action': 'Capitalize on momentum by expanding successful strategies.'
            })
        elif premium_change < -5:
            insights.append({
                'type': 'warning',
                'title': f'Revenue Decline ({comp_type})',
                'description': f'Premium decreased by {abs(premium_change):.1f}% vs previous period.',
                'action': 'Review sales strategies and market conditions immediately.'
            })
    
    if commission_ratio < 10:
        insights.append({
            'type': 'warning',
            'title': 'Low Commission Margin',
            'description': f'Commission margin is {commission_ratio:.1f}% - below optimal levels.',
            'action': 'Negotiate better rates or focus on higher-margin products.'
        })
    
    if len(insights) == 0:
        insights.append({
            'type': 'info',
            'title': 'Performance Summary',
            'description': f'Showing data for {period_label}. Use date filters to analyze different periods.',
            'action': 'Compare with previous periods using filter options above.'
        })
    
    return html.Div([
        # Date Filter Panel
        create_date_filter_panel(),
        
        # Period Label
        html.Div([
            html.H5(f"Viewing: {period_label}", style={
                'color': COLORS['primary'],
                'fontWeight': '600',
                'marginBottom': '1rem'
            })
        ]),
        
        # KPIs
        dbc.Row([
            dbc.Col([
                create_kpi_card("Total Premium", format_currency(total_premium), premium_change, comp_type, COLORS['primary'])
            ], width=6, lg=3, className="mb-3"),
            dbc.Col([
                create_kpi_card("Policies", f"{total_policies:,}", None, None, COLORS['info'])
            ], width=6, lg=3, className="mb-3"),
            dbc.Col([
                create_kpi_card("Commission", format_currency(total_commission), None, f"{commission_ratio:.1f}% margin", COLORS['success'])
            ], width=6, lg=3, className="mb-3"),
            dbc.Col([
                create_kpi_card("Products", str(unique_products), None, None, COLORS['warning'])
            ], width=6, lg=3, className="mb-3"),
        ], className="mb-4"),
        
        # Charts + Insights
        dbc.Row([
            dbc.Col([
                dbc.Row([
                    dbc.Col([
                        create_chart_container("Revenue Trend", revenue_fig)
                    ], width=12, className="mb-3", style={'height': '350px'}),
                ]),
                dbc.Row([
                    dbc.Col([
                        create_chart_container("Product Distribution", product_fig)
                    ], width=12, lg=6, className="mb-3", style={'height': '350px'}),
                    dbc.Col([
                        create_chart_container("Top Insurers", insurer_fig)
                    ], width=12, lg=6, className="mb-3", style={'height': '350px'}),
                ])
            ], width=12, lg=8),
            
            dbc.Col([
                create_insight_card(insights)
            ], width=12, lg=4, className="mb-3")
        ])
    ])

# ==================== OPERATIONAL DASHBOARD ====================

def create_operational_dashboard(df, analytics, period_type='all_time'):
    """Operational dashboard with filtering"""
    
    # Filter data
    start_date, end_date, period_label = get_date_range(period_type)
    filtered_df = filter_data_by_date(df, start_date, end_date)
    
    # Metrics
    total_premium = filtered_df['premium_amount'].sum() if 'premium_amount' in filtered_df.columns else 0
    total_policies = len(filtered_df)
    avg_premium = filtered_df['premium_amount'].mean() if 'premium_amount' in filtered_df.columns else 0
    unique_sellers = filtered_df['sold_by_name'].nunique() if 'sold_by_name' in filtered_df.columns else 0
    
    # Charts similar to executive but with operational focus
    # (Implementation similar to above with filtering applied)
    
    return html.Div([
        html.P(f"Operational Dashboard - {period_label} (Implementation in progress)", style={
            'padding': '2rem',
            'textAlign': 'center',
            'color': COLORS['text_light']
        })
    ])
