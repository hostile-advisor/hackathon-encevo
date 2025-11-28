#!/usr/bin/env python3
"""
Script to add token tracking columns to processed demo data:
- cumulative_tokens: Running sum of tokens gained
- token_spent: Tokens spent when cumulative >= token_price
- covering_exceedance: Whether token spending covered an exceedance (exceeding_pref)
"""

import pandas as pd
import os


def add_token_tracking(input_file, output_file):
    """Add token tracking columns to the processed data"""
    
    # Read the processed CSV
    df = pd.read_csv(input_file)
    
    print(f"Loaded {len(df)} rows from {input_file}")
    
    # Convert ts to datetime for proper sorting
    df['ts'] = pd.to_datetime(df['ts'])
    
    # Initialize new columns
    df['cumulative_tokens'] = 0
    df['token_spent'] = 0
    df['covering_exceedance'] = False
    
    # Process each metering point separately
    for metering_point in df['metering_point_code'].unique():
        # Get indices for this metering point
        mask = df['metering_point_code'] == metering_point
        indices = df[mask].sort_values('ts').index
        
        cumulative = 0
        
        for idx in indices:
            # Add tokens gained
            tokens_gained = df.at[idx, 'token_gained']
            cumulative += tokens_gained
            
            # Store cumulative before spending
            df.at[idx, 'cumulative_tokens'] = cumulative
            
            # Get values
            token_price = df.at[idx, 'token_price']
            exceeding = df.at[idx, 'exceeding_pref']
            load = df.at[idx, 'load']
            reference_power = df.at[idx, 'reference_power']
            
            # Only show token_price if load > reference_power, else set to 0
            if load <= reference_power:
                df.at[idx, 'token_price'] = 0
                token_price = 0
            
            # Check if we can spend tokens (cumulative >= token_price AND load > reference_power)
            if cumulative >= token_price and load > reference_power and token_price > 0:
                # Spend tokens
                df.at[idx, 'token_spent'] = token_price
                cumulative -= token_price
                
                # Mark if this spending covered an exceedance
                if exceeding:
                    df.at[idx, 'covering_exceedance'] = True
            else:
                df.at[idx, 'token_spent'] = 0
                df.at[idx, 'covering_exceedance'] = False
        
        print(f"Processed metering point: {metering_point}")
    
    # Save to output file
    df.to_csv(output_file, index=False)
    
    print(f"\nProcessed data saved to {output_file}")
    print(f"\nSample of processed data:")
    print(df[['metering_point_code', 'ts', 'load', 'exceeding_pref', 'token_gained', 
              'cumulative_tokens', 'token_spent', 'covering_exceedance']].head(30))
    
    print(f"\nColumn statistics:")
    print(f"- Total rows: {len(df)}")
    print(f"- Total tokens gained: {df['token_gained'].sum()}")
    print(f"- Total tokens spent: {df['token_spent'].sum()}")
    print(f"- Exceedances covered by tokens: {df['covering_exceedance'].sum()}")
    print(f"- Total exceedances: {df['exceeding_pref'].sum()}")
    print(f"- Coverage rate: {(df['covering_exceedance'].sum() / df['exceeding_pref'].sum() * 100):.2f}%")


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_file = os.path.join(script_dir, "demo_data_processed.csv")
    output_file = os.path.join(script_dir, "demo_data_with_tokens.csv")
    
    add_token_tracking(input_file, output_file)
    print("\nProcessing complete!")
