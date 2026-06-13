import os
import pandas as pd
from sqlalchemy import create_engine

# Database configuration
DB_USER     = os.getenv('DB_USER', 'user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'password')
DB_HOST     = os.getenv('DB_HOST', 'postgres')
DB_PORT     = os.getenv('DB_PORT', '5432')
DB_NAME     = os.getenv('DB_NAME', 'churn_db')

def load_data():
    """Load customer data from PostgreSQL, fallback to CSV if database is unavailable."""
    try:
        engine = create_engine(
            f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
            connect_args={'connect_timeout': 3}  # 3-second timeout
        )
        query = "SELECT * FROM customers"
        df = pd.read_sql(query, engine)
        print("Successfully loaded data from PostgreSQL database.")
        return df
    except Exception as e:
        print(f"PostgreSQL connection failed ({e}). Falling back to local CSV file...")
        
        # Determine CSV path
        csv_paths = [
            'data/Telco-Customer-Churn.csv',
            '../data/Telco-Customer-Churn.csv',
            'C:\\Users\\ASUS\\OneDrive\\Desktop\\Predictive Analytics for customer churn\\data\\Telco-Customer-Churn.csv'
        ]
        
        csv_file_path = None
        for path in csv_paths:
            if os.path.exists(path):
                csv_file_path = path
                break
                
        if not csv_file_path:
            raise FileNotFoundError("Could not find Telco-Customer-Churn.csv in expected locations.")
            
        # Perform the exact cleaning logic from data/load_data.py
        df = pd.read_csv(csv_file_path)
        df.columns = df.columns.str.strip()
        
        # Rename columns to match the database schema
        df = df.rename(columns={
            'customerID': 'customer_id',
            'SeniorCitizen': 'senior_citizen',
            'PhoneService': 'phone_service',
            'MultipleLines': 'multiple_lines',
            'InternetService': 'internet_service',
            'OnlineSecurity': 'online_security',
            'OnlineBackup': 'online_backup',
            'DeviceProtection': 'device_protection',
            'TechSupport': 'tech_support',
            'StreamingTV': 'streaming_tv',
            'StreamingMovies': 'streaming_movies',
            'PaperlessBilling': 'paperless_billing',
            'MonthlyCharges': 'monthly_charges',
            'TotalCharges': 'total_charges',
            'PaymentMethod': 'payment_method',
            'Churn': 'churn',
            'Partner': 'partner',
            'Dependents': 'dependents',
            'Contract': 'contract'
        })
        
        # Trim whitespace in all string columns
        for col in df.select_dtypes(include=['object']).columns:
            df[col] = df[col].str.strip()
            
        # Convert total_charges to numeric and handle non-numeric issues
        df['total_charges'] = pd.to_numeric(df['total_charges'], errors='coerce')
        df = df.dropna(subset=['total_charges'])
        
        # Remove duplicate records
        df = df.drop_duplicates(subset=['customer_id'])
        
        # Convert data types
        df['senior_citizen'] = df['senior_citizen'].astype(int)
        
        return df

