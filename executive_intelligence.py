"""
Executive Intelligence Module - Real Business Insights
Answers critical business questions, not just shows data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

class ExecutiveIntelligence:
    """Business intelligence for decision makers"""
    
    def __init__(self, df):
        self.df = df
        self._prepare_data()
    
    def _prepare_data(self):
        """Prepare data with necessary calculations"""
        if 'sold_at' in self.df.columns:
            self.df['sold_at'] = pd.to_datetime(self.df['sold_at'], errors='coerce')
            self.df['sale_month'] = self.df['sold_at'].dt.to_period('M')
            self.df['sale_quarter'] = self.df['sold_at'].dt.to_period('Q')
        
        if 'premium_amount' in self.df.columns and 'payin_commission' in self.df.columns:
            self.df['gross_margin'] = self.df['premium_amount'] - self.df['payin_commission']
            self.df['margin_pct'] = (self.df['gross_margin'] / self.df['premium_amount'] * 100).fillna(0)
        
        if 'payin_commission' in self.df.columns and 'payout_commission' in self.df.columns:
            self.df['net_commission'] = self.df['payin_commission'] - self.df['payout_commission'].fillna(0)
    
    # ==================== REVENUE GROWTH INTELLIGENCE ====================
    
    def get_revenue_growth_story(self):
        """Complete revenue growth narrative with drivers"""
        
        # Overall growth
        monthly_revenue = self.df.groupby('sale_month')['premium_amount'].sum().sort_index()
        
        if len(monthly_revenue) < 2:
            return None
        
        current_month = monthly_revenue.iloc[-1]
        prev_month = monthly_revenue.iloc[-2]
        mom_growth = ((current_month - prev_month) / prev_month * 100) if prev_month > 0 else 0
        
        # YoY if data available
        yoy_growth = 0
        if len(monthly_revenue) >= 13:
            year_ago = monthly_revenue.iloc[-13]
            yoy_growth = ((current_month - year_ago) / year_ago * 100) if year_ago > 0 else 0
        
        # Growth drivers - by product
        current_month_str = monthly_revenue.index[-1]
        prev_month_str = monthly_revenue.index[-2]
        
        current_product = self.df[self.df['sale_month'] == current_month_str].groupby('product')['premium_amount'].sum()
        prev_product = self.df[self.df['sale_month'] == prev_month_str].groupby('product')['premium_amount'].sum()
        
        product_growth = {}
        for product in current_product.index:
            curr = current_product.get(product, 0)
            prev = prev_product.get(product, 0)
            growth = curr - prev
            product_growth[product] = {
                'current': curr,
                'previous': prev,
                'absolute_growth': growth,
                'pct_growth': ((curr - prev) / prev * 100) if prev > 0 else 0
            }
        
        # Top growth driver
        top_driver = max(product_growth.items(), key=lambda x: x[1]['absolute_growth'])
        bottom_driver = min(product_growth.items(), key=lambda x: x[1]['absolute_growth'])
        
        # Volume vs Price
        current_policies = len(self.df[self.df['sale_month'] == current_month_str])
        prev_policies = len(self.df[self.df['sale_month'] == prev_month_str])
        volume_growth = ((current_policies - prev_policies) / prev_policies * 100) if prev_policies > 0 else 0
        
        avg_premium_current = current_month / current_policies if current_policies > 0 else 0
        avg_premium_prev = prev_month / prev_policies if prev_policies > 0 else 0
        price_growth = ((avg_premium_current - avg_premium_prev) / avg_premium_prev * 100) if avg_premium_prev > 0 else 0
        
        return {
            'current_revenue': current_month,
            'prev_revenue': prev_month,
            'mom_growth': mom_growth,
            'yoy_growth': yoy_growth,
            'volume_growth': volume_growth,
            'price_growth': price_growth,
            'top_growth_driver': {'product': top_driver[0], **top_driver[1]},
            'bottom_growth_driver': {'product': bottom_driver[0], **bottom_driver[1]},
            'product_breakdown': product_growth,
            'monthly_trend': monthly_revenue.tail(6).to_dict()
        }
    
    # ==================== CUSTOMER RETENTION INTELLIGENCE ====================
    
    def get_retention_intelligence(self):
        """Customer retention and repeat business analysis"""
        
        if 'proposer_details_phone_number' not in self.df.columns:
            return None
        
        # Use phone number as customer identifier
        customer_df = self.df[self.df['proposer_details_phone_number'].notna()].copy()
        
        # Count policies per customer
        customer_policies = customer_df.groupby('proposer_details_phone_number').agg({
            'id': 'count',
            'premium_amount': 'sum',
            'sold_at': ['min', 'max']
        })
        
        customer_policies.columns = ['policy_count', 'total_premium', 'first_purchase', 'last_purchase']
        
        # Customer segments
        total_customers = len(customer_policies)
        repeat_customers = len(customer_policies[customer_policies['policy_count'] > 1])
        one_time_customers = total_customers - repeat_customers
        
        repeat_rate = (repeat_customers / total_customers * 100) if total_customers > 0 else 0
        
        # Revenue from repeat vs new
        repeat_revenue = customer_policies[customer_policies['policy_count'] > 1]['total_premium'].sum()
        new_revenue = customer_policies[customer_policies['policy_count'] == 1]['total_premium'].sum()
        
        # Average customer value
        avg_customer_value = customer_policies['total_premium'].mean()
        avg_policies_per_customer = customer_policies['policy_count'].mean()
        
        # Renewal analysis (if business_type available)
        renewal_rate = 0
        if 'business_type' in self.df.columns:
            total_eligible = len(self.df)
            renewals = len(self.df[self.df['business_type'] == 'Renewal'])
            renewal_rate = (renewals / total_eligible * 100) if total_eligible > 0 else 0
        
        # Customer lifetime (in months)
        customer_policies['lifetime_days'] = (customer_policies['last_purchase'] - customer_policies['first_purchase']).dt.days
        avg_customer_lifetime_months = customer_policies['lifetime_days'].mean() / 30 if len(customer_policies) > 0 else 0
        
        return {
            'total_customers': total_customers,
            'repeat_customers': repeat_customers,
            'one_time_customers': one_time_customers,
            'repeat_rate': repeat_rate,
            'repeat_revenue': repeat_revenue,
            'new_revenue': new_revenue,
            'repeat_revenue_pct': (repeat_revenue / (repeat_revenue + new_revenue) * 100) if (repeat_revenue + new_revenue) > 0 else 0,
            'avg_customer_value': avg_customer_value,
            'avg_policies_per_customer': avg_policies_per_customer,
            'renewal_rate': renewal_rate,
            'avg_customer_lifetime_months': avg_customer_lifetime_months
        }
    
    # ==================== CUSTOMER LTV INTELLIGENCE ====================
    
    def get_ltv_intelligence(self):
        """Customer Lifetime Value analysis"""
        
        if 'proposer_details_phone_number' not in self.df.columns:
            return None
        
        customer_df = self.df[self.df['proposer_details_phone_number'].notna()].copy()
        
        # Calculate LTV per customer
        customer_ltv = customer_df.groupby('proposer_details_phone_number').agg({
            'premium_amount': 'sum',
            'net_commission': 'sum',
            'id': 'count',
            'sold_at': ['min', 'max']
        })
        
        customer_ltv.columns = ['total_revenue', 'total_profit', 'policies', 'first_date', 'last_date']
        customer_ltv['lifetime_months'] = ((customer_ltv['last_date'] - customer_ltv['first_date']).dt.days / 30).fillna(1)
        customer_ltv['monthly_value'] = customer_ltv['total_revenue'] / customer_ltv['lifetime_months']
        
        # Segment customers by value
        customer_ltv['value_segment'] = pd.qcut(customer_ltv['total_revenue'], q=4, 
                                                  labels=['Low', 'Medium', 'High', 'VIP'], 
                                                  duplicates='drop')
        
        # Segment analysis
        segment_analysis = customer_ltv.groupby('value_segment').agg({
            'total_revenue': ['sum', 'mean', 'count'],
            'total_profit': 'sum',
            'policies': 'mean'
        }).round(2)
        
        # Top customers
        top_customers = customer_ltv.nlargest(10, 'total_revenue')[['total_revenue', 'total_profit', 'policies', 'lifetime_months']]
        
        # Average LTV metrics
        avg_ltv = customer_ltv['total_revenue'].mean()
        median_ltv = customer_ltv['total_revenue'].median()
        avg_profit_per_customer = customer_ltv['total_profit'].mean()
        
        # Calculate CAC (simplified - using average acquisition cost)
        # Assuming first policy commission as CAC proxy
        if 'payin_commission' in self.df.columns:
            avg_cac = self.df.groupby('proposer_details_phone_number')['payin_commission'].first().mean()
            ltv_to_cac_ratio = avg_ltv / avg_cac if avg_cac > 0 else 0
        else:
            avg_cac = 0
            ltv_to_cac_ratio = 0
        
        return {
            'avg_ltv': avg_ltv,
            'median_ltv': median_ltv,
            'avg_profit_per_customer': avg_profit_per_customer,
            'avg_cac': avg_cac,
            'ltv_to_cac_ratio': ltv_to_cac_ratio,
            'segment_analysis': segment_analysis.to_dict(),
            'top_10_customers': top_customers.to_dict('index'),
            'total_customer_base': len(customer_ltv),
            'vip_count': len(customer_ltv[customer_ltv['value_segment'] == 'VIP']) if 'VIP' in customer_ltv['value_segment'].values else 0
        }
    
    # ==================== COST PRESSURE INTELLIGENCE ====================
    
    def get_cost_intelligence(self):
        """Cost structure and pressure points"""
        
        # Commission costs
        total_revenue = self.df['premium_amount'].sum()
        total_payin_commission = self.df['payin_commission'].sum() if 'payin_commission' in self.df.columns else 0
        total_payout_commission = self.df['payout_commission'].sum() if 'payout_commission' in self.df.columns else 0
        
        # Cost ratios
        payin_ratio = (total_payin_commission / total_revenue * 100) if total_revenue > 0 else 0
        payout_ratio = (total_payout_commission / total_revenue * 100) if total_revenue > 0 else 0
        net_margin_ratio = ((total_revenue - total_payin_commission) / total_revenue * 100) if total_revenue > 0 else 0
        
        # Cost by product
        product_costs = self.df.groupby('product').agg({
            'premium_amount': 'sum',
            'payin_commission': 'sum',
            'payout_commission': 'sum'
        })
        
        product_costs['payin_pct'] = (product_costs['payin_commission'] / product_costs['premium_amount'] * 100).round(2)
        product_costs['payout_pct'] = (product_costs['payout_commission'] / product_costs['premium_amount'] * 100).round(2)
        product_costs['net_margin'] = product_costs['premium_amount'] - product_costs['payin_commission']
        product_costs['net_margin_pct'] = (product_costs['net_margin'] / product_costs['premium_amount'] * 100).round(2)
        
        # Identify high-cost products
        high_cost_products = product_costs.nlargest(3, 'payin_pct')
        low_margin_products = product_costs.nsmallest(3, 'net_margin_pct')
        
        # Trend analysis - are costs increasing?
        if 'sale_month' in self.df.columns:
            monthly_costs = self.df.groupby('sale_month').agg({
                'premium_amount': 'sum',
                'payin_commission': 'sum'
            })
            monthly_costs['cost_ratio'] = (monthly_costs['payin_commission'] / monthly_costs['premium_amount'] * 100).round(2)
            
            if len(monthly_costs) >= 2:
                current_ratio = monthly_costs['cost_ratio'].iloc[-1]
                prev_ratio = monthly_costs['cost_ratio'].iloc[-2]
                cost_trend = 'increasing' if current_ratio > prev_ratio else 'decreasing'
                cost_change = current_ratio - prev_ratio
            else:
                cost_trend = 'stable'
                cost_change = 0
        else:
            cost_trend = 'unknown'
            cost_change = 0
        
        return {
            'total_revenue': total_revenue,
            'total_payin_commission': total_payin_commission,
            'total_payout_commission': total_payout_commission,
            'net_commission': total_payin_commission - total_payout_commission,
            'payin_ratio': payin_ratio,
            'payout_ratio': payout_ratio,
            'net_margin_ratio': net_margin_ratio,
            'product_costs': product_costs.to_dict('index'),
            'high_cost_products': high_cost_products.to_dict('index'),
            'low_margin_products': low_margin_products.to_dict('index'),
            'cost_trend': cost_trend,
            'cost_change': cost_change
        }
    
    # ==================== TEAM INTELLIGENCE ====================
    
    def get_team_intelligence(self):
        """Team performance and productivity analysis"""
        
        if 'sold_by_name' not in self.df.columns:
            return None
        
        # Individual performance
        seller_performance = self.df.groupby('sold_by_name').agg({
            'premium_amount': ['sum', 'mean', 'count'],
            'payin_commission': 'sum',
            'net_commission': 'sum'
        })
        
        seller_performance.columns = ['total_revenue', 'avg_deal_size', 'policies', 'commission_earned', 'net_profit']
        seller_performance['profit_per_policy'] = (seller_performance['net_profit'] / seller_performance['policies']).round(2)
        
        # Performance distribution
        total_sellers = len(seller_performance)
        top_20_pct = int(total_sellers * 0.2)
        bottom_20_pct = int(total_sellers * 0.2)
        
        top_performers = seller_performance.nlargest(max(1, top_20_pct), 'total_revenue')
        bottom_performers = seller_performance.nsmallest(max(1, bottom_20_pct), 'total_revenue')
        
        # Pareto analysis - do top 20% generate 80% revenue?
        top_20_revenue = top_performers['total_revenue'].sum()
        total_revenue = seller_performance['total_revenue'].sum()
        top_20_contribution = (top_20_revenue / total_revenue * 100) if total_revenue > 0 else 0
        
        # Productivity metrics
        avg_policies_per_seller = seller_performance['policies'].mean()
        avg_revenue_per_seller = seller_performance['total_revenue'].mean()
        median_revenue_per_seller = seller_performance['total_revenue'].median()
        
        # Performance variance (indicates training need)
        revenue_std = seller_performance['total_revenue'].std()
        revenue_cv = (revenue_std / avg_revenue_per_seller) if avg_revenue_per_seller > 0 else 0
        
        # Team hierarchy analysis
        if 'reports_to' in self.df.columns:
            manager_performance = self.df[self.df['reports_to'].notna()].groupby('reports_to').agg({
                'premium_amount': 'sum',
                'sold_by_name': 'nunique',
                'id': 'count'
            })
            manager_performance.columns = ['team_revenue', 'team_size', 'team_policies']
            manager_performance['revenue_per_seller'] = (manager_performance['team_revenue'] / manager_performance['team_size']).round(2)
            
            best_manager = manager_performance.nlargest(1, 'revenue_per_seller')
        else:
            manager_performance = None
            best_manager = None
        
        return {
            'total_sellers': total_sellers,
            'top_performers': top_performers.to_dict('index'),
            'bottom_performers': bottom_performers.to_dict('index'),
            'top_20_contribution': top_20_contribution,
            'avg_policies_per_seller': avg_policies_per_seller,
            'avg_revenue_per_seller': avg_revenue_per_seller,
            'median_revenue_per_seller': median_revenue_per_seller,
            'performance_variance_cv': revenue_cv,
            'manager_performance': manager_performance.to_dict('index') if manager_performance is not None else None,
            'best_manager': best_manager.to_dict('index') if best_manager is not None else None,
            'sellers_needing_attention': list(bottom_performers.head(5).index)
        }

