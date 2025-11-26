# Configuration for InsureTech MIS Dashboard

# Application Settings
APP_NAME = "InsureTech MIS Dashboard"
APP_VERSION = "1.0.0"
DEBUG = True
HOST = "0.0.0.0"
PORT = 8050

# Data Settings
DATA_FOLDER = "data"
CACHE_ENABLED = True
CACHE_TIMEOUT = 300  # 5 minutes

# Analytics Settings
DEFAULT_DATE_RANGE_DAYS = 90
PREDICTION_MONTHS = 3
TOP_N_PERFORMERS = 10

# Insight Thresholds
THRESHOLDS = {
    'high_growth': 20,  # % growth to be considered high
    'low_growth': -10,  # % decline to trigger warning
    'high_concentration': 60,  # % of revenue from one product
    'low_commission_margin': 5,  # % commission margin threshold
    'low_renewal_rate': 20,  # % renewal rate threshold
    'inactive_days': 30,  # Days without sale to be considered inactive
}

# Color Scheme
COLORS = {
    'primary': '#1e3a8a',
    'secondary': '#3b82f6',
    'success': '#10b981',
    'warning': '#f59e0b',
    'danger': '#ef4444',
    'info': '#06b6d4',
    'light': '#f8fafc',
    'dark': '#1e293b',
}

# User Roles
ROLES = {
    'CXO': 'cxo',
    'REGIONAL_MANAGER': 'regional_manager',
    'SALES_MANAGER': 'sales_manager',
    'SALES_EXECUTIVE': 'sales_executive'
}

# Product Categories
PRODUCT_CATEGORIES = {
    'MOTOR': ['Two Wheeler', 'Four Wheeler', 'Commercial Vehicle'],
    'HEALTH': ['Health', 'Health Top-up', 'Health Add-on'],
    'LIFE': ['Life', 'Term', 'Endowment', 'ULIP'],
    'TRAVEL': ['Travel'],
    'COMMERCIAL': ['Commercial Lines']
}

# Indian States (for regional filtering)
INDIAN_STATES = [
    'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
    'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand',
    'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur',
    'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab',
    'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura',
    'Uttar Pradesh', 'Uttarakhand', 'West Bengal',
    'Delhi', 'Jammu and Kashmir', 'Ladakh', 'Puducherry', 'Chandigarh'
]

# Export Settings
EXPORT_FORMATS = ['xlsx', 'csv', 'pdf']
MAX_EXPORT_ROWS = 100000

