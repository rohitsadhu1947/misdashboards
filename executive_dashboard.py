"""
Executive Dashboard - Answers Business Questions
Revenue Growth | Customer Retention | LTV | Cost Pressure | Team Performance
"""

import plotly.graph_objects as go
from dash import html, dcc
import dash_bootstrap_components as dbc
import pandas as pd
from executive_intelligence import ExecutiveIntelligence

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

def create_business_question_card(question, answer, insight, action, metric_color):
    """Card that answers a specific business question"""
    return html.Div([
        html.Div([
            html.H6(question, style={
                'fontSize': '1rem',
                'fontWeight': '700',
                'color': COLORS['text'],
                'marginBottom': '1rem'
            }),
            html.H2(answer, style={
                'fontSize': '2.5rem',
                'fontWeight': '800',
                'color': metric_color,
                'marginBottom': '0.75rem'
            }),
            html.P(insight, style={
                'fontSize': '0.9rem',
                'color': COLORS['text_light'],
                'marginBottom': '1rem',
                'lineHeight': '1.6'
            }),
            html.Div([
                html.Div(style={
                    'width': '4px',
                    'height': '100%',
                    'background': COLORS['primary'],
                    'marginRight': '12px'
                }),
                html.P([
                    html.Strong("Action: "),
                    html.Span(action)
                ], style={
                    'fontSize': '0.9rem',
                    'color': COLORS['text'],
                    'margin': '0',
                    'fontWeight': '500'
                })
            ], style={'display': 'flex', 'alignItems': 'flex-start'})
        ], style={'padding': '2rem'})
    ], style={
        'background': COLORS['surface'],
        'borderRadius': '12px',
        'border': f'1px solid {COLORS["border"]}',
        'height': '100%',
        'boxShadow': '0 2px 4px rgba(0,0,0,0.04)'
    })

def create_executive_dashboard(df):
    """Real executive dashboard answering business questions"""
    
    intel = ExecutiveIntelligence(df)
    
    # Get all intelligence
    revenue_intel = intel.get_revenue_growth_story()
    retention_intel = intel.get_retention_intelligence()
    ltv_intel = intel.get_ltv_intelligence()
    cost_intel = intel.get_cost_intelligence()
    team_intel = intel.get_team_intelligence()
    
    # Build dashboard
    components = []
    
    # SECTION 1: REVENUE GROWTH
    if revenue_intel:
        growth_color = COLORS['success'] if revenue_intel['mom_growth'] > 0 else COLORS['danger']
        
        # Growth story card
        top_driver = revenue_intel['top_growth_driver']
        bottom_driver = revenue_intel['bottom_growth_driver']
        
        growth_insight = f"MoM growth of {revenue_intel['mom_growth']:.1f}% driven by {top_driver['product']} (+{format_currency(top_driver['absolute_growth'])}). {bottom_driver['product']} declined {format_currency(abs(bottom_driver['absolute_growth']))}."
        
        growth_action = f"Double down on {top_driver['product']} marketing. Fix {bottom_driver['product']} - investigate why it's declining."
        
        components.append(
            html.Div([
                html.H4("💰 Revenue Growth Intelligence", style={'fontWeight': '700', 'marginBottom': '1.5rem', 'color': COLORS['text']}),
                dbc.Row([
                    dbc.Col([
                        create_business_question_card(
                            "Are we growing?",
                            f"{revenue_intel['mom_growth']:+.1f}%",
                            growth_insight,
                            growth_action,
                            growth_color
                        )
                    ], width=12, lg=6, className="mb-3"),
                    
                    dbc.Col([
                        create_business_question_card(
                            "What's driving growth?",
                            f"Volume: {revenue_intel['volume_growth']:+.1f}%\nPrice: {revenue_intel['price_growth']:+.1f}%",
                            f"Growth is {'volume' if abs(revenue_intel['volume_growth']) > abs(revenue_intel['price_growth']) else 'price'}-driven. {'Selling more policies' if abs(revenue_intel['volume_growth']) > abs(revenue_intel['price_growth']) else 'Higher premiums per policy'}.",
                            "Focus on increasing both - more customers AND higher deal sizes through upselling.",
                            COLORS['info']
                        )
                    ], width=12, lg=6, className="mb-3"),
                ])
            ], className="mb-4")
        )
    
    # SECTION 2: CUSTOMER RETENTION
    if retention_intel:
        retention_color = COLORS['success'] if retention_intel['repeat_rate'] > 30 else COLORS['warning']
        
        retention_insight = f"{retention_intel['repeat_customers']:,} customers bought multiple policies. Repeat customers generate {retention_intel['repeat_revenue_pct']:.1f}% of revenue."
        
        retention_action = f"{'Excellent! Replicate retention strategies.' if retention_intel['repeat_rate'] > 30 else 'Build customer loyalty program. Current repeat rate is low.'}"
        
        components.append(
            html.Div([
                html.H4("🔄 Customer Retention Intelligence", style={'fontWeight': '700', 'marginBottom': '1.5rem', 'color': COLORS['text']}),
                dbc.Row([
                    dbc.Col([
                        create_business_question_card(
                            "Are customers coming back?",
                            f"{retention_intel['repeat_rate']:.1f}%",
                            retention_insight,
                            retention_action,
                            retention_color
                        )
                    ], width=12, lg=6, className="mb-3"),
                    
                    dbc.Col([
                        create_business_question_card(
                            "What's renewal rate?",
                            f"{retention_intel['renewal_rate']:.1f}%",
                            f"Renewal rate shows customer satisfaction. {retention_intel['avg_customer_lifetime_months']:.0f} months average relationship.",
                            f"{'Good renewal health!' if retention_intel['renewal_rate'] > 40 else 'Improve renewal outreach - customers are not renewing enough.'}",
                            COLORS['success'] if retention_intel['renewal_rate'] > 40 else COLORS['warning']
                        )
                    ], width=12, lg=6, className="mb-3"),
                ])
            ], className="mb-4")
        )
    
    # SECTION 3: CUSTOMER LTV
    if ltv_intel:
        ltv_color = COLORS['success'] if ltv_intel['ltv_to_cac_ratio'] > 3 else COLORS['warning']
        
        ltv_insight = f"Average customer worth {format_currency(ltv_intel['avg_ltv'])}. Top {ltv_intel['vip_count']} VIP customers. LTV:CAC ratio is {ltv_intel['ltv_to_cac_ratio']:.1f}x."
        
        ltv_action = f"{'Healthy LTV:CAC ratio. Scale acquisition.' if ltv_intel['ltv_to_cac_ratio'] > 3 else 'LTV:CAC ratio too low. Reduce acquisition costs or increase customer value.'}"
        
        components.append(
            html.Div([
                html.H4("💎 Customer Value Intelligence", style={'fontWeight': '700', 'marginBottom': '1.5rem', 'color': COLORS['text']}),
                dbc.Row([
                    dbc.Col([
                        create_business_question_card(
                            "What's customer lifetime value?",
                            format_currency(ltv_intel['avg_ltv']),
                            ltv_insight,
                            ltv_action,
                            ltv_color
                        )
                    ], width=12, lg=6, className="mb-3"),
                    
                    dbc.Col([
                        create_business_question_card(
                            "Who are my VIP customers?",
                            f"{ltv_intel['vip_count']:,}",
                            f"Top 25% customers generating disproportionate value. VIP segment needs special treatment.",
                            "Create VIP retention program. Assign dedicated relationship managers.",
                            COLORS['warning']
                        )
                    ], width=12, lg=6, className="mb-3"),
                ])
            ], className="mb-4")
        )
    
    # SECTION 4: COST PRESSURE
    if cost_intel:
        margin_color = COLORS['success'] if cost_intel['net_margin_ratio'] > 85 else COLORS['warning']
        
        worst_product = list(cost_intel['low_margin_products'].keys())[0] if cost_intel['low_margin_products'] else 'N/A'
        
        cost_insight = f"Commission costs are {cost_intel['payin_ratio']:.1f}% of revenue. Net margin {cost_intel['net_margin_ratio']:.1f}%. Costs are {cost_intel['cost_trend']}."
        
        cost_action = f"{'Negotiate better commission rates from insurers.' if cost_intel['cost_trend'] == 'increasing' else 'Maintain current cost discipline.'} Review {worst_product} - lowest margin product."
        
        components.append(
            html.Div([
                html.H4("💰 Cost & Margin Intelligence", style={'fontWeight': '700', 'marginBottom': '1.5rem', 'color': COLORS['text']}),
                dbc.Row([
                    dbc.Col([
                        create_business_question_card(
                            "Are costs under control?",
                            f"{cost_intel['net_margin_ratio']:.1f}%",
                            cost_insight,
                            cost_action,
                            margin_color
                        )
                    ], width=12, lg=6, className="mb-3"),
                    
                    dbc.Col([
                        create_business_question_card(
                            "Which products are profitable?",
                            format_currency(cost_intel['net_commission']),
                            f"Net commission after payouts. Payin {cost_intel['payin_ratio']:.1f}%, payout {cost_intel['payout_ratio']:.1f}%.",
                            "Focus sales on highest net margin products. Reduce low-margin product push.",
                            COLORS['success']
                        )
                    ], width=12, lg=6, className="mb-3"),
                ])
            ], className="mb-4")
        )
    
    # SECTION 5: TEAM PERFORMANCE
    if team_intel:
        performance_color = COLORS['warning'] if team_intel['performance_variance_cv'] > 1 else COLORS['success']
        
        team_insight = f"Top 20% sellers generate {team_intel['top_20_contribution']:.1f}% of revenue. High variance (CV: {team_intel['performance_variance_cv']:.2f}) indicates training opportunity."
        
        team_action = f"Immediate: Coach bottom performers - {', '.join(team_intel['sellers_needing_attention'][:3])}. Have top sellers share best practices."
        
        components.append(
            html.Div([
                html.H4("👥 Team Performance Intelligence", style={'fontWeight': '700', 'marginBottom': '1.5rem', 'color': COLORS['text']}),
                dbc.Row([
                    dbc.Col([
                        create_business_question_card(
                            "Is my team balanced?",
                            f"Top 20% = {team_intel['top_20_contribution']:.0f}%",
                            team_insight,
                            team_action,
                            performance_color
                        )
                    ], width=12, lg=6, className="mb-3"),
                    
                    dbc.Col([
                        create_business_question_card(
                            "Who needs attention?",
                            f"{len(team_intel['sellers_needing_attention'])} sellers",
                            f"Bottom performers: {', '.join(team_intel['sellers_needing_attention'][:5])}. Median revenue: {format_currency(team_intel['median_revenue_per_seller'])}.",
                            "Set up 1-on-1 coaching sessions this week. Create improvement plans with 30-day targets.",
                            COLORS['danger']
                        )
                    ], width=12, lg=6, className="mb-3"),
                ])
            ], className="mb-4")
        )
    
    return html.Div(components)

