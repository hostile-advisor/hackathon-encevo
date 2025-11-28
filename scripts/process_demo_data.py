#!/usr/bin/env python3
"""
Script to process demo_data.csv and add calculated columns:
- reference_power: Always 3
- exceeding_pref: True if load > 3
- token_gained: 1 if load < 3 during busy hours (6:00-9:00 and 18:00-22:00), else 0
- token_price: 40 during busy hours (6:00-9:00 and 18:00-22:00), else 20
"""

import pandas as pd
from datetime import datetime

def is_busy_hour(timestamp):
    """Check if timestamp falls in busy hours (6:00-9:00 or 18:00-22:00)"""
    hour = timestamp.hour
    return (6 <= hour < 9) or (18 <= hour < 22)

def process_data(input_file, output_file):
    """Process the demo data and add calculated columns"""
    
    # Read CSV (no header in the original file)
    df = pd.read_csv(input_file, header=None, names=['metering_point_code', 'ts', 'load'])
    
    print(f"Loaded {len(df)} rows from {input_file}")
    
    # Convert timestamp column to datetime
    df['ts'] = pd.to_datetime(df['ts'])
    
    # Add reference_power column (always 3)
    df['reference_power'] = 3.0
    
    # Add exceeding_pref column (True if load > 3)
    df['exceeding_pref'] = df['load'] > 3.0
    
    # Add token_gained column (1 if load < 3 during busy hours, else 0)
    df['is_busy_hour'] = df['ts'].apply(is_busy_hour)
    df['token_gained'] = 0
    df.loc[(df['load'] < 3.0) & (df['is_busy_hour'] == True), 'token_gained'] = 1
    
    # Add token_price column (40 during busy hours, 20 otherwise)
    df['token_price'] = 20
    df.loc[df['is_busy_hour'] == True, 'token_price'] = 40
    
    # Drop temporary column
    df.drop('is_busy_hour', axis=1, inplace=True)
    
    # Reorder columns
    df = df[['metering_point_code', 'ts', 'load', 'reference_power', 'exceeding_pref', 'token_gained', 'token_price']]
    
    # Save to output file
    df.to_csv(output_file, index=False)
    
    print(f"Processed data saved to {output_file}")
    print(f"\nSample of processed data:")
    print(df.head(20))
    print(f"\nColumn statistics:")
    print(f"- Total rows: {len(df)}")
    print(f"- Rows exceeding P-ref: {df['exceeding_pref'].sum()}")
    print(f"- Total tokens gained: {df['token_gained'].sum()}")
    print(f"- Rows with token_price=40: {(df['token_price'] == 40).sum()}")
    print(f"- Rows with token_price=20: {(df['token_price'] == 20).sum()}")

if __name__ == "__main__":
    import os
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_file = os.path.join(script_dir, "demo_data.csv")
    output_file = os.path.join(script_dir, "demo_data_processed.csv")
    
    process_data(input_file, output_file)
    print("\nProcessing complete!")
