"""
Data Processing Module for InsureTech MIS Dashboard
Handles data loading, cleaning, and transformation
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
from pathlib import Path


class InsuranceDataProcessor:
    """Process and clean insurance policy data"""
    
    def __init__(self, data_paths=None):
        """
        Initialize the data processor
        
        Args:
            data_paths: List of paths to CSV files or single path
        """
        self.data_paths = data_paths or []
        self.df = None
        self.processed = False
        
    def load_data(self, data_paths=None):
        """Load data from CSV files"""
        if data_paths:
            self.data_paths = data_paths if isinstance(data_paths, list) else [data_paths]
            
        if not self.data_paths:
            raise ValueError("No data paths provided")
        
        print(f"Loading {len(self.data_paths)} file(s)...")
        
        dfs = []
        for path in self.data_paths:
            try:
                df = pd.read_csv(path, low_memory=False)
                dfs.append(df)
                print(f"✓ Loaded {path}: {len(df)} records")
            except Exception as e:
                print(f"✗ Error loading {path}: {str(e)}")
        
        if dfs:
            self.df = pd.concat(dfs, ignore_index=True)
            print(f"\n✓ Total records loaded: {len(self.df)}")
            return self.df
        else:
            raise ValueError("No data could be loaded")
    
    def clean_and_transform(self):
        """Clean and transform the data"""
        if self.df is None:
            raise ValueError("No data loaded. Call load_data() first")
        
        print("\nCleaning and transforming data...")
        
        # Convert date columns
        date_columns = ['login_date', 'sold_at', 'policy_start_date', 'policy_end_date', 
                       'payment_date', 'upload_date', 'registration_date', 'expiry_date']
        
        for col in date_columns:
            if col in self.df.columns:
                self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
        
        # Convert numeric columns
        numeric_columns = ['premium_amount', 'paying_amount', 'payin_commission', 
                          'payout_commission', 'idv', 'sum_insured', 'gst',
                          'third_party_premium', 'own_damage_premium',
                          'net_third_party_premium', 'net_own_damage_premium']
        
        for col in numeric_columns:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        
        # Extract key information from org_specific_data JSON
        if 'org_specific_data' in self.df.columns:
            self._extract_org_specific_data()
        
        # Create derived columns
        self._create_derived_columns()
        
        # Clean text columns
        text_columns = ['product', 'company_name', 'business_type', 'sold_by_name', 
                       'state', 'policy_status']
        for col in text_columns:
            if col in self.df.columns:
                self.df[col] = self.df[col].astype(str).str.strip()
        
        self.processed = True
        print("✓ Data cleaning completed")
        
        return self.df
    
    def _extract_org_specific_data(self):
        """Extract useful information from JSON fields"""
        try:
            def safe_extract(json_str, key):
                try:
                    if pd.isna(json_str) or json_str == '':
                        return None
                    data = json.loads(json_str) if isinstance(json_str, str) else json_str
                    return data.get(key)
                except:
                    return None
            
            # Extract commission percentages and other metrics
            self.df['commission_percentage'] = self.df['org_specific_data'].apply(
                lambda x: safe_extract(x, 'COMMISSION_PERCENTAGE')
            )
            self.df['reports_to'] = self.df['org_specific_data'].apply(
                lambda x: safe_extract(x, 'REPORTS_TO')
            )
            self.df['branch_name'] = self.df['org_specific_data'].apply(
                lambda x: safe_extract(x, 'BRANCH NAME')
            )
            
        except Exception as e:
            print(f"Warning: Could not extract org_specific_data: {str(e)}")
    
    def _create_derived_columns(self):
        """Create useful derived columns"""
        
        # Policy duration in days
        if 'policy_start_date' in self.df.columns and 'policy_end_date' in self.df.columns:
            self.df['policy_duration_days'] = (
                self.df['policy_end_date'] - self.df['policy_start_date']
            ).dt.days
        
        # Premium category
        if 'premium_amount' in self.df.columns:
            self.df['premium_category'] = pd.cut(
                self.df['premium_amount'],
                bins=[0, 1000, 5000, 10000, 50000, float('inf')],
                labels=['<1K', '1K-5K', '5K-10K', '10K-50K', '50K+']
            )
        
        # Month and quarter for time-based analysis
        if 'sold_at' in self.df.columns:
            self.df['sale_month'] = self.df['sold_at'].dt.to_period('M')
            self.df['sale_quarter'] = self.df['sold_at'].dt.to_period('Q')
            self.df['sale_year'] = self.df['sold_at'].dt.year
            self.df['sale_month_name'] = self.df['sold_at'].dt.strftime('%B %Y')
        
        # Business type standardization
        if 'business_type' in self.df.columns:
            self.df['business_type'] = self.df['business_type'].replace({
                'New': 'New Business',
                'Renewal': 'Renewal',
                'Rollover': 'Rollover'
            })
        
        # Product category grouping
        if 'product' in self.df.columns:
            self.df['product_category'] = self.df['product'].apply(self._categorize_product)
        
        # Net premium calculation
        if 'premium_amount' in self.df.columns and 'gst' in self.df.columns:
            self.df['net_premium'] = self.df['premium_amount'] - self.df['gst'].fillna(0)
        
        # Commission margin
        if 'payin_commission' in self.df.columns and 'premium_amount' in self.df.columns:
            self.df['commission_margin_pct'] = (
                self.df['payin_commission'] / self.df['premium_amount'].replace(0, np.nan) * 100
            )
    
    @staticmethod
    def _categorize_product(product):
        """Categorize products into main categories"""
        product = str(product).upper()
        
        if 'TWO' in product or '2W' in product or 'BIKE' in product or 'MOTORCYCLE' in product:
            return 'Two Wheeler'
        elif 'FOUR' in product or '4W' in product or 'CAR' in product or 'PRIVATE' in product:
            return 'Four Wheeler'
        elif 'COMMERCIAL' in product or 'CV' in product or 'GCV' in product:
            return 'Commercial Vehicle'
        elif 'HEALTH' in product:
            return 'Health'
        elif 'TRAVEL' in product:
            return 'Travel'
        elif 'LIFE' in product or 'TERM' in product:
            return 'Life'
        else:
            return 'Other'
    
    def get_summary_stats(self):
        """Get summary statistics of the data"""
        if not self.processed:
            raise ValueError("Data not processed. Call clean_and_transform() first")
        
        stats = {
            'total_records': len(self.df),
            'total_premium': self.df['premium_amount'].sum() if 'premium_amount' in self.df.columns else 0,
            'total_commission': self.df['payin_commission'].sum() if 'payin_commission' in self.df.columns else 0,
            'unique_products': self.df['product'].nunique() if 'product' in self.df.columns else 0,
            'unique_sellers': self.df['sold_by_name'].nunique() if 'sold_by_name' in self.df.columns else 0,
            'unique_companies': self.df['company_name'].nunique() if 'company_name' in self.df.columns else 0,
            'date_range': {
                'start': self.df['sold_at'].min().strftime('%Y-%m-%d') if 'sold_at' in self.df.columns else 'N/A',
                'end': self.df['sold_at'].max().strftime('%Y-%m-%d') if 'sold_at' in self.df.columns else 'N/A'
            }
        }
        
        return stats
    
    def filter_by_role(self, role, user_id=None, **filters):
        """
        Filter data based on user role and permissions
        
        Args:
            role: 'cxo', 'regional_manager', 'sales_manager', 'sales_executive'
            user_id: User identifier for role-based filtering
            **filters: Additional filters (product, date_range, etc.)
        """
        filtered_df = self.df.copy()
        
        # Apply role-based filtering
        if role == 'sales_executive' and user_id:
            filtered_df = filtered_df[filtered_df['sold_by'] == user_id]
        elif role == 'sales_manager' and user_id:
            # Filter for team members reporting to this manager
            filtered_df = filtered_df[filtered_df['reports_to'] == user_id]
        elif role == 'regional_manager' and filters.get('region'):
            filtered_df = filtered_df[filtered_df['state'] == filters['region']]
        # CXO sees everything
        
        # Apply additional filters
        if filters.get('product'):
            filtered_df = filtered_df[filtered_df['product'] == filters['product']]
        
        if filters.get('date_from'):
            filtered_df = filtered_df[filtered_df['sold_at'] >= pd.to_datetime(filters['date_from'])]
        
        if filters.get('date_to'):
            filtered_df = filtered_df[filtered_df['sold_at'] <= pd.to_datetime(filters['date_to'])]
        
        return filtered_df


def load_sample_data():
    """Helper function to load data from predefined locations"""
    # Check for data in Downloads folder
    downloads_path = Path.home() / 'Downloads'
    
    data_files = [
        downloads_path / 'part_aa - part_aa.csv.csv',
        downloads_path / 'part_ab - part_ab.csv.csv',
        downloads_path / 'part_ac - part_ac.csv.csv',
        downloads_path / 'part_ad - part_ad.csv.csv',
        downloads_path / 'part_ae - part_ae.csv.csv',
        downloads_path / 'part_af - part_af.csv.csv',
        downloads_path / 'part_ag - part_ag.csv.csv',
    ]
    
    # Filter to existing files
    existing_files = [str(f) for f in data_files if f.exists()]
    
    if not existing_files:
        raise FileNotFoundError(
            "No data files found. Please place your CSV files in the Downloads folder or "
            "specify paths when creating the InsuranceDataProcessor."
        )
    
    processor = InsuranceDataProcessor(existing_files)
    processor.load_data()
    processor.clean_and_transform()
    
    return processor


if __name__ == '__main__':
    # Test the data processor
    print("Testing Data Processor...")
    processor = load_sample_data()
    stats = processor.get_summary_stats()
    
    print("\n" + "="*50)
    print("DATA SUMMARY")
    print("="*50)
    for key, value in stats.items():
        print(f"{key}: {value}")
    print("="*50)

