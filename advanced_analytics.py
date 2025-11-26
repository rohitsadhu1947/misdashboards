"""
Advanced Analytics Modules for ICE MIS
Real business intelligence from actual data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class AdvancedInsuranceAnalytics:
    """Deep analytics using all available data"""
    
    def __init__(self, df):
        self.df = df
        
    # ==================== ADD-ON PENETRATION ANALYSIS ====================
    
    def get_addon_analysis(self):
        """Analyze add-on penetration and revenue impact"""
        addons = {
            'zero_dep': 'Zero Depreciation',
            'engine_protection': 'Engine Protection',
            'roadside_assistance': 'Roadside Assistance',
            'pa_cover': 'PA Cover',
            'ncb_protection': 'NCB Protection',
            'consumable': 'Consumables',
            'key_and_lock_replacement': 'Key & Lock',
            'invoice_cover': 'Invoice Cover'
        }
        
        results = []
        for col, name in addons.items():
            if col in self.df.columns:
                # Count policies with this addon
                with_addon = self.df[self.df[col] == 'Yes'] if self.df[col].dtype == 'object' else self.df[self.df[col] == True]
                penetration = (len(with_addon) / len(self.df) * 100) if len(self.df) > 0 else 0
                
                # Revenue impact
                avg_premium_with = with_addon['premium_amount'].mean() if len(with_addon) > 0 and 'premium_amount' in with_addon.columns else 0
                avg_premium_without = self.df[self.df[col] != 'Yes']['premium_amount'].mean() if 'premium_amount' in self.df.columns else 0
                
                results.append({
                    'addon': name,
                    'penetration': penetration,
                    'count': len(with_addon),
                    'avg_premium_with': avg_premium_with,
                    'avg_premium_without': avg_premium_without,
                    'uplift': avg_premium_with - avg_premium_without
                })
        
        return pd.DataFrame(results)
    
    # ==================== GEOGRAPHY ANALYSIS ====================
    
    def get_state_performance(self):
        """State-wise performance metrics"""
        if 'state' not in self.df.columns:
            return pd.DataFrame()
        
        state_perf = self.df.groupby('state').agg({
            'premium_amount': ['sum', 'mean', 'count'],
            'payin_commission': 'sum',
            'sold_by_name': 'nunique'
        }).round(2)
        
        state_perf.columns = ['total_premium', 'avg_premium', 'policy_count', 'commission', 'sellers']
        state_perf['commission_ratio'] = (state_perf['commission'] / state_perf['total_premium'] * 100).round(2)
        
        return state_perf.sort_values('total_premium', ascending=False).reset_index()
    
    def get_rto_analysis(self):
        """RTO-wise analysis for motor insurance"""
        if 'rto_code' not in self.df.columns:
            return pd.DataFrame()
        
        rto_data = self.df[self.df['rto_code'].notna()].groupby('rto_code').agg({
            'premium_amount': ['sum', 'count', 'mean'],
            'idv': 'mean'
        }).round(2)
        
        rto_data.columns = ['total_premium', 'policies', 'avg_premium', 'avg_idv']
        return rto_data.sort_values('total_premium', ascending=False).head(20).reset_index()
    
    # ==================== PRODUCT DEEP DIVE ====================
    
    def get_product_addon_matrix(self):
        """Product vs Add-on penetration matrix"""
        if 'product' not in self.df.columns:
            return {}
        
        addons = ['zero_dep', 'engine_protection', 'roadside_assistance', 'pa_cover']
        matrix = {}
        
        for product in self.df['product'].unique():
            product_df = self.df[self.df['product'] == product]
            addon_rates = {}
            
            for addon in addons:
                if addon in product_df.columns:
                    rate = (product_df[addon] == 'Yes').sum() / len(product_df) * 100 if len(product_df) > 0 else 0
                    addon_rates[addon] = round(rate, 2)
            
            matrix[product] = addon_rates
        
        return matrix
    
    # ==================== VEHICLE ANALYSIS (MOTOR) ====================
    
    def get_make_model_performance(self):
        """Analyze performance by vehicle make and model"""
        if 'make' not in self.df.columns or 'model' not in self.df.columns:
            return pd.DataFrame()
        
        vehicle_perf = self.df[self.df['make'].notna()].groupby(['make', 'model']).agg({
            'premium_amount': ['sum', 'count', 'mean'],
            'idv': 'mean'
        }).round(2)
        
        vehicle_perf.columns = ['total_premium', 'policies', 'avg_premium', 'avg_idv']
        return vehicle_perf.sort_values('total_premium', ascending=False).head(30).reset_index()
    
    def get_age_wise_analysis(self):
        """Vehicle age analysis"""
        if 'registration_date' not in self.df.columns:
            return pd.DataFrame()
        
        df_copy = self.df.copy()
        df_copy['registration_date'] = pd.to_datetime(df_copy['registration_date'], errors='coerce')
        df_copy['vehicle_age'] = (datetime.now() - df_copy['registration_date']).dt.days / 365
        
        # Categorize
        df_copy['age_bucket'] = pd.cut(df_copy['vehicle_age'], 
                                       bins=[-1, 1, 3, 5, 8, 100],
                                       labels=['<1 Year', '1-3 Years', '3-5 Years', '5-8 Years', '8+ Years'])
        
        age_analysis = df_copy.groupby('age_bucket').agg({
            'premium_amount': ['sum', 'mean', 'count'],
            'idv': 'mean'
        }).round(2)
        
        age_analysis.columns = ['total_premium', 'avg_premium', 'policies', 'avg_idv']
        return age_analysis.reset_index()
    
    # ==================== CLAIMS ANALYSIS ====================
    
    def get_claims_profile(self):
        """Analyze claims behavior"""
        if 'has_filed_claim' not in self.df.columns:
            return {}
        
        total = len(self.df)
        with_claims = len(self.df[self.df['has_filed_claim'] == 'Yes'])
        
        claims_rate = (with_claims / total * 100) if total > 0 else 0
        
        # Premium comparison
        avg_premium_with_claims = self.df[self.df['has_filed_claim'] == 'Yes']['premium_amount'].mean()
        avg_premium_no_claims = self.df[self.df['has_filed_claim'] != 'Yes']['premium_amount'].mean()
        
        return {
            'total_policies': total,
            'with_claims': with_claims,
            'claims_rate': round(claims_rate, 2),
            'avg_premium_with_claims': round(avg_premium_with_claims, 2),
            'avg_premium_no_claims': round(avg_premium_no_claims, 2)
        }
    
    # ==================== NCB ANALYSIS ====================
    
    def get_ncb_distribution(self):
        """No Claims Bonus distribution"""
        if 'previous_ncb' not in self.df.columns and 'new_ncb' not in self.df.columns:
            return pd.DataFrame()
        
        ncb_data = []
        
        if 'previous_ncb' in self.df.columns:
            prev_ncb = self.df['previous_ncb'].value_counts().to_dict()
            for ncb, count in prev_ncb.items():
                ncb_data.append({'ncb_level': ncb, 'type': 'Previous', 'count': count})
        
        if 'new_ncb' in self.df.columns:
            new_ncb = self.df['new_ncb'].value_counts().to_dict()
            for ncb, count in new_ncb.items():
                ncb_data.append({'ncb_level': ncb, 'type': 'New', 'count': count})
        
        return pd.DataFrame(ncb_data)
    
    # ==================== BUSINESS TYPE ANALYSIS ====================
    
    def get_renewal_vs_new_analysis(self):
        """Analyze renewal vs new business patterns"""
        if 'business_type' not in self.df.columns:
            return {}
        
        business_breakdown = self.df.groupby('business_type').agg({
            'premium_amount': ['sum', 'mean', 'count'],
            'payin_commission': 'sum'
        }).round(2)
        
        business_breakdown.columns = ['total_premium', 'avg_premium', 'count', 'commission']
        
        return business_breakdown.to_dict('index')
    
    # ==================== CONVERSION ANALYSIS ====================
    
    def get_conversion_time_analysis(self):
        """Analyze time from login to sale"""
        if 'login_date' not in self.df.columns or 'sold_at' not in self.df.columns:
            return {}
        
        df_copy = self.df.copy()
        df_copy['login_date'] = pd.to_datetime(df_copy['login_date'], errors='coerce')
        df_copy['sold_at'] = pd.to_datetime(df_copy['sold_at'], errors='coerce')
        
        df_copy['conversion_days'] = (df_copy['sold_at'] - df_copy['login_date']).dt.days
        
        return {
            'avg_conversion_days': df_copy['conversion_days'].mean(),
            'median_conversion_days': df_copy['conversion_days'].median(),
            'same_day_conversions': len(df_copy[df_copy['conversion_days'] == 0]),
            'same_day_rate': len(df_copy[df_copy['conversion_days'] == 0]) / len(df_copy) * 100
        }
    
    # ==================== COMMISSION OPTIMIZATION ====================
    
    def get_commission_analysis(self):
        """Deep dive into commission structure"""
        if 'payin_commission' not in self.df.columns or 'payout_commission' not in self.df.columns:
            return {}
        
        df_clean = self.df[(self.df['payin_commission'] > 0) & (self.df['payout_commission'] >= 0)]
        
        total_payin = df_clean['payin_commission'].sum()
        total_payout = df_clean['payout_commission'].sum()
        net_margin = total_payin - total_payout
        
        # By product
        product_commission = df_clean.groupby('product').agg({
            'payin_commission': 'sum',
            'payout_commission': 'sum',
            'premium_amount': 'sum'
        })
        
        product_commission['net_margin'] = product_commission['payin_commission'] - product_commission['payout_commission']
        product_commission['margin_pct'] = (product_commission['net_margin'] / product_commission['premium_amount'] * 100).round(2)
        
        return {
            'total_payin': round(total_payin, 2),
            'total_payout': round(total_payout, 2),
            'net_margin': round(net_margin, 2),
            'margin_pct': round(net_margin / total_payin * 100, 2) if total_payin > 0 else 0,
            'by_product': product_commission.to_dict('index')
        }
    
    # ==================== SELLER HIERARCHY ANALYSIS ====================
    
    def get_hierarchy_performance(self):
        """Analyze performance by reporting structure"""
        if 'reports_to' not in self.df.columns:
            return pd.DataFrame()
        
        hierarchy_perf = self.df[self.df['reports_to'].notna()].groupby('reports_to').agg({
            'premium_amount': ['sum', 'count'],
            'sold_by_name': 'nunique',
            'payin_commission': 'sum'
        }).round(2)
        
        hierarchy_perf.columns = ['total_premium', 'policies', 'team_size', 'commission']
        hierarchy_perf['avg_per_seller'] = (hierarchy_perf['total_premium'] / hierarchy_perf['team_size']).round(2)
        
        return hierarchy_perf.sort_values('total_premium', ascending=False).reset_index()

