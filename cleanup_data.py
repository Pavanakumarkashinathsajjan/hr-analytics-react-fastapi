import mysql.connector
import os
from database import get_mysql_connection, execute_query, append_to_gsheet, write_to_gsheet
import pandas as pd

def cleanup_and_sync():
    print("Starting cleanup...")
    
    connection = get_mysql_connection()
    cursor = connection.cursor(dictionary=True)
    
    # 1. Identify IDs to delete: not REGEXP '^EMP[0-9]+$' or null critical fields
    query = """
    SELECT employee_id FROM employee_master 
    WHERE employee_id NOT REGEXP '^EMP[0-9]+$' 
    OR full_name IS NULL 
    OR email IS NULL
    """
    cursor.execute(query)
    invalid_ids = [row['employee_id'] for row in cursor.fetchall()]
    
    if invalid_ids:
        print(f"Found {len(invalid_ids)} invalid IDs: {invalid_ids}")
        ids_str = "', '".join(invalid_ids)
        
        # 2. Delete from related tables
        tables = ['attrition_events', 'performance_engagement', 'compensation', 'employment_history']
        for table in tables:
            try:
                cursor.execute(f"DELETE FROM {table} WHERE employee_id IN ('{ids_str}')")
                print(f"Cleaned {table}")
            except Exception as e:
                print(f"Error cleaning {table}: {e}")
                
        # 3. Delete from employee_master
        cursor.execute(f"DELETE FROM employee_master WHERE employee_id IN ('{ids_str}')")
        print("Cleaned employee_master")
    else:
        print("No invalid IDs found.")
    
    # Also ensure exactly 1140 (if more exist) by trimming newest ones if they are still extra
    # (The user previously asked for 1140, then asked to clean invalid IDs. 
    # Usually this happens if the 1140 included the bad ones.)
    
    connection.commit()
    
    # 4. Sync to Google Sheets
    print("Syncing to Google Sheets...")
    import numpy as np
    from decimal import Decimal
    
    # Sync each table
    sync_tables = {
        'employee_master': 'employee_master',
        'employment_history': 'employment_history',
        'compensation': 'compensation',
        'performance_engagement': 'performance_engagement',
        'attrition_events': 'attrition_events'
    }
    
    for table, worksheet in sync_tables.items():
        # Using explicit column names to ensure order from DESC
        cursor.execute(f"DESC {table}")
        columns = [row['Field'] for row in cursor.fetchall()]
        cols_str = ", ".join(columns)
        
        cursor.execute(f"SELECT {cols_str} FROM {table}")
        data = cursor.fetchall()
        if data:
            df = pd.DataFrame(data, columns=columns)
            
            # Robust data cleaning for JSON serialization in GSheets
            for col in df.columns:
                # Convert timestamps to strings
                if pd.api.types.is_datetime64_any_dtype(df[col]):
                    df[col] = df[col].dt.strftime('%Y-%m-%d %H:%M:%S').replace('NaT', '')
                
                # Convert Decimals to floats
                df[col] = df[col].apply(lambda x: float(x) if isinstance(x, Decimal) else x)
                
                # Handle non-JSON compliant floats (NaN, Inf)
                if pd.api.types.is_float_dtype(df[col]):
                    df[col] = df[col].replace([np.inf, -np.inf], 0.0).fillna(0.0)
                
                # Convert anything else date-like or object-like to string if needed
                if df[col].dtype == object:
                    # Convert date objects to strings
                    df[col] = df[col].apply(lambda x: str(x) if x is not None else "")
            
            success = write_to_gsheet(worksheet, df)
            print(f"Sync {table} to {worksheet}: {'Success' if success else 'Failed'}")
        else:
            print(f"No data for {table}")

    cursor.close()
    connection.close()
    print("Cleanup and Sync complete.")

if __name__ == "__main__":
    cleanup_and_sync()
