"""
Analytics Module for InsureTech MIS Dashboard
Generates actionable insights and predictions
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from scipy import stats


class InsuranceAnalytics:
    """Advanced analytics for insurance data"""
    
    def __init__(self, df):
        """
        Initialize analytics with dataframe
        
        Args:
            df: Processed pandas DataFrame from InsuranceDataProcessor
        """
        self.df = df
    
    # ==================== CXO ANALYTICS ====================
    
    def get_cxo_metrics(self):
        """Strategic metrics for CXO dashboard"""
        metrics = {}
        
        # Revenue Metrics
        metrics['total_gwp'] = self.df['premium_amount'].sum() if 'premium_amount' in self.df.columns else 0
        metrics['total_commission'] = self.df['payin_commission'].sum() if 'payin_commission' in self.df.columns else 0
        metrics['avg_premium'] = self.df['premium_amount'].mean() if 'premium_amount' in self.df.columns else 0
        metrics['total_policies'] = len(self.df)
        
        # Product and seller counts
        metrics['unique_products'] = self.df['product'].nunique() if 'product' in self.df.columns else 0
        metrics['unique_sellers'] = self.df['sold_by_name'].nunique() if 'sold_by_name' in self.df.columns else 0
        metrics['unique_companies'] = self.df['company_name'].nunique() if 'company_name' in self.df.columns else 0
        
        # Growth Metrics
        metrics['growth'] = self._calculate_growth()
        
        # Product Mix
        metrics['product_mix'] = self._get_product_mix()
        
        # Profitability
        metrics['commission_ratio'] = (
            metrics['total_commission'] / metrics['total_gwp'] * 100 
            if metrics['total_gwp'] > 0 else 0
        )
        
        # Market Share by Insurer
        metrics['insurer_market_share'] = self._get_insurer_market_share()
        
        # Business Type Distribution
        metrics['business_type_split'] = self._get_business_type_split()
        
        return metrics
    
    def get_cxo_insights(self):
        """Actionable insights for CXO"""
        insights = []
        
        # Revenue trend insight
        growth = self._calculate_growth()
        if growth['mom_growth'] > 10:
            insights.append({
                'type': 'positive',
                'priority': 'high',
                'title': 'Strong Revenue Growth',
                'description': f'Month-over-month premium growth of {growth["mom_growth"]:.1f}% indicates strong market momentum.',
                'action': 'Consider expanding sales team in high-performing regions.'
            })
        elif growth['mom_growth'] < -5:
            insights.append({
                'type': 'warning',
                'priority': 'high',
                'title': 'Revenue Decline Alert',
                'description': f'Premium declined by {abs(growth["mom_growth"]):.1f}% last month.',
                'action': 'Review sales strategies and competitive positioning immediately.'
            })
        
        # Product concentration risk
        product_mix = self._get_product_mix()
        if len(product_mix) > 0:
            top_product_share = product_mix.iloc[0]['percentage']
            if top_product_share > 60:
                insights.append({
                    'type': 'warning',
                    'priority': 'medium',
                    'title': 'High Product Concentration',
                    'description': f'{product_mix.iloc[0]["product"]} accounts for {top_product_share:.1f}% of revenue.',
                    'action': 'Diversify product portfolio to reduce dependency risk.'
                })
        
        # Commission margin insight
        if 'commission_margin_pct' in self.df.columns:
            avg_commission_pct = self.df['commission_margin_pct'].mean()
        else:
            avg_commission_pct = 0
        
        if avg_commission_pct > 0 and avg_commission_pct < 5:
            insights.append({
                'type': 'warning',
                'priority': 'high',
                'title': 'Low Commission Margins',
                'description': f'Average commission margin is only {avg_commission_pct:.2f}%.',
                'action': 'Negotiate better rates with insurers or focus on higher-margin products.'
            })
        
        # Renewal vs New business
        business_split = self._get_business_type_split()
        renewal_pct = business_split.get('Renewal', 0)
        if renewal_pct < 20:
            insights.append({
                'type': 'opportunity',
                'priority': 'medium',
                'title': 'Low Renewal Rate',
                'description': f'Only {renewal_pct:.1f}% of business is renewals.',
                'action': 'Implement customer retention program to improve renewal rates.'
            })
        
        return insights
    
    # ==================== REGIONAL MANAGER ANALYTICS ====================
    
    def get_regional_metrics(self, region=None):
        """Metrics for regional managers"""
        df = self.df[self.df['state'] == region] if region else self.df
        
        metrics = {
            'total_policies': len(df),
            'total_premium': df['premium_amount'].sum(),
            'avg_premium': df['premium_amount'].mean(),
            'total_commission': df['payin_commission'].sum(),
            'unique_sellers': df['sold_by_name'].nunique(),
            'policies_per_seller': len(df) / max(df['sold_by_name'].nunique(), 1)
        }
        
        # Top performing sellers
        metrics['top_sellers'] = self._get_top_performers(df, 'sold_by_name', top_n=10)
        
        # Product performance in region
        metrics['product_performance'] = df.groupby('product').agg({
            'premium_amount': 'sum',
            'id': 'count'
        }).sort_values('premium_amount', ascending=False).head(5)
        
        # Monthly trend
        metrics['monthly_trend'] = self._get_monthly_trend(df)
        
        return metrics
    
    def get_regional_insights(self, region=None):
        """Actionable insights for regional managers"""
        df = self.df[self.df['state'] == region] if region else self.df
        insights = []
        
        # Seller performance variance
        seller_performance = df.groupby('sold_by_name')['premium_amount'].sum()
        if len(seller_performance) > 1:
            cv = seller_performance.std() / seller_performance.mean()
            if cv > 1:
                insights.append({
                    'type': 'opportunity',
                    'priority': 'high',
                    'title': 'High Performance Variance',
                    'description': 'Large gaps between top and bottom performers.',
                    'action': 'Implement peer mentoring and training for underperformers.'
                })
        
        # Identify inactive sellers
        last_30_days = df[df['sold_at'] >= (datetime.now() - timedelta(days=30))]
        active_sellers = set(last_30_days['sold_by_name'].unique())
        all_sellers = set(df['sold_by_name'].unique())
        inactive = all_sellers - active_sellers
        
        if len(inactive) > 0:
            insights.append({
                'type': 'warning',
                'priority': 'medium',
                'title': f'{len(inactive)} Inactive Sellers',
                'description': f'{len(inactive)} sellers have not made any sales in the last 30 days.',
                'action': 'Re-engage inactive sellers or redistribute territories.'
            })
        
        return insights
    
    # ==================== SALES MANAGER ANALYTICS ====================
    
    def get_team_metrics(self, manager_id=None):
        """Metrics for sales managers"""
        if manager_id:
            df = self.df[self.df['reports_to'] == manager_id]
        else:
            df = self.df
        
        metrics = {
            'team_size': df['sold_by_name'].nunique(),
            'total_policies': len(df),
            'total_premium': df['premium_amount'].sum(),
            'avg_premium_per_policy': df['premium_amount'].mean(),
            'policies_per_person': len(df) / max(df['sold_by_name'].nunique(), 1)
        }
        
        # Conversion funnel (if data available)
        metrics['conversion_metrics'] = self._estimate_conversion_metrics(df)
        
        # Team leaderboard
        metrics['leaderboard'] = self._get_team_leaderboard(df)
        
        # Product-wise performance
        metrics['product_performance'] = df.groupby('product')['premium_amount'].sum().sort_values(ascending=False)
        
        return metrics
    
    def get_team_insights(self, manager_id=None):
        """Actionable insights for sales managers"""
        if manager_id:
            df = self.df[self.df['reports_to'] == manager_id]
        else:
            df = self.df
        
        insights = []
        
        # Identify top and bottom performers
        leaderboard = self._get_team_leaderboard(df)
        if len(leaderboard) >= 2:
            top_performer = leaderboard.iloc[0]
            bottom_performer = leaderboard.iloc[-1]
            
            if top_performer['premium'] > bottom_performer['premium'] * 3:
                insights.append({
                    'type': 'opportunity',
                    'priority': 'high',
                    'title': 'Performance Gap Identified',
                    'description': f'{top_performer["seller"]} is outperforming {bottom_performer["seller"]} by {(top_performer["premium"]/bottom_performer["premium"]):.1f}x.',
                    'action': f'Have {top_performer["seller"]} mentor {bottom_performer["seller"]} on best practices.'
                })
        
        # Product specialization opportunity
        seller_products = df.groupby(['sold_by_name', 'product'])['premium_amount'].sum().reset_index()
        for seller in df['sold_by_name'].unique():
            seller_data = seller_products[seller_products['sold_by_name'] == seller]
            if len(seller_data) > 0:
                top_product = seller_data.loc[seller_data['premium_amount'].idxmax(), 'product']
                top_product_share = seller_data['premium_amount'].max() / seller_data['premium_amount'].sum()
                
                if top_product_share > 0.7:
                    insights.append({
                        'type': 'opportunity',
                        'priority': 'medium',
                        'title': f'{seller} - Product Specialization',
                        'description': f'{seller} excels at {top_product} ({top_product_share*100:.0f}% of sales).',
                        'action': f'Position {seller} as {top_product} specialist and cross-train on other products.'
                    })
        
        return insights[:5]  # Return top 5 insights
    
    # ==================== SALES EXECUTIVE ANALYTICS ====================
    
    def get_executive_metrics(self, executive_id):
        """Metrics for individual sales executives"""
        df = self.df[self.df['sold_by'] == executive_id]
        
        metrics = {
            'total_policies': len(df),
            'total_premium': df['premium_amount'].sum(),
            'avg_premium': df['premium_amount'].mean(),
            'total_commission': df['payin_commission'].sum(),
            'products_sold': df['product'].nunique()
        }
        
        # Daily activity metrics
        metrics['daily_avg_policies'] = self._get_daily_average(df)
        
        # Product breakdown
        metrics['product_breakdown'] = df.groupby('product').agg({
            'premium_amount': 'sum',
            'id': 'count'
        })
        
        # Performance vs team average
        team_df = self.df  # All team members
        metrics['vs_team'] = {
            'my_avg_premium': metrics['avg_premium'],
            'team_avg_premium': team_df['premium_amount'].mean(),
            'percentile': stats.percentileofscore(
                team_df.groupby('sold_by')['premium_amount'].sum(),
                metrics['total_premium']
            )
        }
        
        # Recent performance (last 30 days)
        recent_df = df[df['sold_at'] >= (datetime.now() - timedelta(days=30))]
        metrics['last_30_days'] = {
            'policies': len(recent_df),
            'premium': recent_df['premium_amount'].sum()
        }
        
        return metrics
    
    def get_executive_insights(self, executive_id):
        """Personalized insights for sales executives"""
        df = self.df[self.df['sold_by'] == executive_id]
        insights = []
        
        # Performance trend
        last_month = df[df['sold_at'] >= (datetime.now() - timedelta(days=30))]
        prev_month = df[(df['sold_at'] >= (datetime.now() - timedelta(days=60))) & 
                        (df['sold_at'] < (datetime.now() - timedelta(days=30)))]
        
        if len(prev_month) > 0:
            mom_growth = (len(last_month) - len(prev_month)) / len(prev_month) * 100
            if mom_growth > 20:
                insights.append({
                    'type': 'positive',
                    'priority': 'high',
                    'title': 'Excellent Performance!',
                    'description': f'Your sales increased by {mom_growth:.1f}% last month.',
                    'action': 'Keep up the great work! Document your successful strategies.'
                })
            elif mom_growth < -20:
                insights.append({
                    'type': 'warning',
                    'priority': 'high',
                    'title': 'Sales Dip',
                    'description': f'Your sales decreased by {abs(mom_growth):.1f}% last month.',
                    'action': 'Review your pipeline and increase customer outreach.'
                })
        
        # Product opportunity
        all_products = set(self.df['product'].unique())
        my_products = set(df['product'].unique())
        untapped = all_products - my_products
        
        if len(untapped) > 0:
            # Find most profitable untapped product
            untapped_revenue = self.df[self.df['product'].isin(untapped)].groupby('product')['premium_amount'].mean()
            if len(untapped_revenue) > 0:
                best_untapped = untapped_revenue.idxmax()
                insights.append({
                    'type': 'opportunity',
                    'priority': 'medium',
                    'title': 'New Product Opportunity',
                    'description': f'You haven\'t sold {best_untapped} yet. Average premium: ₹{untapped_revenue.max():.0f}',
                    'action': f'Get trained on {best_untapped} to expand your portfolio.'
                })
        
        # Customer value optimization
        if 'premium_amount' in df.columns:
            avg_premium = df['premium_amount'].mean()
            team_avg = self.df['premium_amount'].mean()
            
            if avg_premium < team_avg * 0.8:
                insights.append({
                    'type': 'opportunity',
                    'priority': 'medium',
                    'title': 'Increase Average Deal Size',
                    'description': f'Your avg premium (₹{avg_premium:.0f}) is below team average (₹{team_avg:.0f}).',
                    'action': 'Focus on upselling and cross-selling to increase deal value.'
                })
        
        return insights
    
    # ==================== PREDICTIVE ANALYTICS ====================
    
    def predict_next_month_revenue(self):
        """Predict next month's revenue using linear regression"""
        if 'sale_month' not in self.df.columns:
            return None
        
        monthly_data = self.df.groupby('sale_month')['premium_amount'].sum().reset_index()
        monthly_data['month_num'] = range(len(monthly_data))
        
        if len(monthly_data) < 3:
            return None
        
        X = monthly_data['month_num'].values.reshape(-1, 1)
        y = monthly_data['premium_amount'].values
        
        model = LinearRegression()
        model.fit(X, y)
        
        next_month = len(monthly_data)
        predicted = model.predict([[next_month]])[0]
        
        # Calculate confidence
        last_3_months_avg = monthly_data.tail(3)['premium_amount'].mean()
        confidence = 'high' if abs(predicted - last_3_months_avg) / last_3_months_avg < 0.2 else 'medium'
        
        return {
            'predicted_revenue': predicted,
            'confidence': confidence,
            'trend': 'up' if model.coef_[0] > 0 else 'down',
            'monthly_growth_rate': model.coef_[0] / monthly_data['premium_amount'].mean() * 100
        }
    
    # ==================== CUSTOMER ANALYTICS ====================
    
    def analyze_customer_satisfaction(self):
        """
        Analyze customer satisfaction proxies
        (In real scenario, this would use actual CSAT/NPS data)
        """
        metrics = {}
        
        # Proxy: Renewal rate (if business_type data available)
        if 'business_type' in self.df.columns:
            total_policies = len(self.df)
            renewals = len(self.df[self.df['business_type'] == 'Renewal'])
            metrics['renewal_rate'] = renewals / total_policies * 100 if total_policies > 0 else 0
        
        # Proxy: Policy duration (longer = more satisfied)
        if 'policy_duration_days' in self.df.columns:
            metrics['avg_policy_duration'] = self.df['policy_duration_days'].mean()
        
        # Proxy: Premium size (higher = more trust)
        metrics['avg_premium'] = self.df['premium_amount'].mean()
        metrics['premium_trend'] = self._get_premium_trend()
        
        return metrics
    
    # ==================== HELPER METHODS ====================
    
    def _calculate_growth(self):
        """Calculate month-over-month and year-over-year growth"""
        if 'sale_month' not in self.df.columns:
            return {'mom_growth': 0, 'yoy_growth': 0}
        
        monthly_premium = self.df.groupby('sale_month')['premium_amount'].sum().sort_index()
        
        if len(monthly_premium) < 2:
            return {'mom_growth': 0, 'yoy_growth': 0}
        
        # Month-over-month
        current_month = monthly_premium.iloc[-1]
        previous_month = monthly_premium.iloc[-2]
        mom_growth = (current_month - previous_month) / previous_month * 100 if previous_month > 0 else 0
        
        # Year-over-year (if data available)
        yoy_growth = 0
        if len(monthly_premium) >= 13:
            year_ago = monthly_premium.iloc[-13]
            yoy_growth = (current_month - year_ago) / year_ago * 100 if year_ago > 0 else 0
        
        return {
            'mom_growth': mom_growth,
            'yoy_growth': yoy_growth,
            'current_month_revenue': current_month,
            'previous_month_revenue': previous_month
        }
    
    def _get_product_mix(self):
        """Get product mix by revenue"""
        if 'product' not in self.df.columns:
            return pd.DataFrame()
        
        product_revenue = self.df.groupby('product')['premium_amount'].sum().sort_values(ascending=False)
        total_revenue = product_revenue.sum()
        
        result = pd.DataFrame({
            'product': product_revenue.index,
            'revenue': product_revenue.values,
            'percentage': (product_revenue.values / total_revenue * 100) if total_revenue > 0 else 0
        })
        
        return result
    
    def _get_insurer_market_share(self):
        """Get market share by insurer"""
        if 'company_name' not in self.df.columns:
            return pd.DataFrame()
        
        insurer_revenue = self.df.groupby('company_name')['premium_amount'].sum().sort_values(ascending=False)
        total_revenue = insurer_revenue.sum()
        
        result = pd.DataFrame({
            'insurer': insurer_revenue.index,
            'revenue': insurer_revenue.values,
            'percentage': (insurer_revenue.values / total_revenue * 100) if total_revenue > 0 else 0
        })
        
        return result.head(10)
    
    def _get_business_type_split(self):
        """Get business type distribution"""
        if 'business_type' not in self.df.columns:
            return {}
        
        split = self.df.groupby('business_type')['premium_amount'].sum()
        total = split.sum()
        
        return {bt: (val / total * 100) if total > 0 else 0 for bt, val in split.items()}
    
    def _get_top_performers(self, df, group_by, top_n=10):
        """Get top performers by any grouping"""
        performers = df.groupby(group_by).agg({
            'premium_amount': 'sum',
            'id': 'count'
        }).sort_values('premium_amount', ascending=False).head(top_n)
        
        performers.columns = ['total_premium', 'policy_count']
        return performers
    
    def _get_monthly_trend(self, df):
        """Get monthly trend data"""
        if 'sale_month' not in df.columns:
            return pd.DataFrame()
        
        trend = df.groupby('sale_month').agg({
            'premium_amount': 'sum',
            'id': 'count'
        }).sort_index()
        
        trend.columns = ['premium', 'policies']
        return trend
    
    def _estimate_conversion_metrics(self, df):
        """Estimate conversion metrics (placeholder for actual funnel data)"""
        # In a real scenario, you'd have lead/quote/policy data
        policies = len(df)
        
        return {
            'policies_issued': policies,
            'estimated_quotes': int(policies * 1.5),  # Assuming 67% conversion
            'estimated_leads': int(policies * 3),  # Assuming 33% lead-to-policy
            'quote_to_policy_rate': 67,
            'lead_to_policy_rate': 33
        }
    
    def _get_team_leaderboard(self, df):
        """Get team leaderboard"""
        leaderboard = df.groupby('sold_by_name').agg({
            'premium_amount': 'sum',
            'id': 'count'
        }).sort_values('premium_amount', ascending=False)
        
        leaderboard.columns = ['premium', 'policies']
        leaderboard['rank'] = range(1, len(leaderboard) + 1)
        leaderboard['seller'] = leaderboard.index
        
        return leaderboard.reset_index(drop=True)
    
    def _get_daily_average(self, df):
        """Get daily average policies"""
        if 'sold_at' not in df.columns:
            return 0
        
        unique_days = df['sold_at'].dt.date.nunique()
        return len(df) / max(unique_days, 1)
    
    def _get_premium_trend(self):
        """Get premium trend direction"""
        if 'sale_month' not in self.df.columns:
            return 'stable'
        
        monthly_avg = self.df.groupby('sale_month')['premium_amount'].mean().sort_index()
        
        if len(monthly_avg) < 2:
            return 'stable'
        
        last_3 = monthly_avg.tail(3).mean()
        prev_3 = monthly_avg.tail(6).head(3).mean() if len(monthly_avg) >= 6 else monthly_avg.head(3).mean()
        
        if last_3 > prev_3 * 1.1:
            return 'increasing'
        elif last_3 < prev_3 * 0.9:
            return 'decreasing'
        else:
            return 'stable'

