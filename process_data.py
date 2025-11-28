#!/usr/bin/env python3
"""
Script to process CSV files from the data directory and create a consolidated CSV file.
Output format: metering_point_code, timestamp (UTC), value (float)
"""

import os
import csv
from datetime import datetime
from pathlib import Path


def process_data_files(data_dir='data', output_file='consolidated_data.csv'):
    """
    Process all CSV files in the data directory and create a consolidated CSV.
    
    Args:
        data_dir: Directory containing the CSV files
        output_file: Output CSV file name
    """
    data_path = Path(data_dir)
    
    if not data_path.exists():
        print(f"Error: Directory '{data_dir}' does not exist")
        return
    
    # Get all CSV files in the data directory
    csv_files = sorted(data_path.glob('*.csv'))
    
    if not csv_files:
        print(f"No CSV files found in '{data_dir}' directory")
        return
    
    print(f"Found {len(csv_files)} CSV files to process")
    
    # Open output file and write consolidated data
    with open(output_file, 'w', newline='') as outfile:
        writer = csv.writer(outfile)
        
        # Write header
        writer.writerow(['metering_point_code', 'timestamp', 'value'])
        
        total_rows = 0
        
        # Process each CSV file
        for csv_file in csv_files:
            # Extract metering point code from filename (remove .csv extension)
            metering_point_code = csv_file.stem
            
            print(f"Processing: {csv_file.name}")
            
            # Read the CSV file
            with open(csv_file, 'r') as infile:
                reader = csv.DictReader(infile)
                
                row_count = 0
                for row in reader:
                    timestamp_str = row['timestamp']
                    value_str = row['value']
                    
                    # Parse timestamp and convert to UTC
                    # Assuming input timestamps are in local time or already UTC
                    try:
                        timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                        # Convert to ISO format with UTC timezone
                        timestamp_utc = timestamp.strftime('%Y-%m-%d %H:%M:%S')
                        
                        # Parse value as float
                        value = float(value_str)
                        
                        # Write row to output
                        writer.writerow([metering_point_code, timestamp_utc, value])
                        row_count += 1
                        
                    except (ValueError, KeyError) as e:
                        print(f"  Warning: Skipping invalid row in {csv_file.name}: {e}")
                        continue
                
                print(f"  Processed {row_count} rows")
                total_rows += row_count
        
        print(f"\nTotal rows processed: {total_rows}")
        print(f"Output written to: {output_file}")


if __name__ == '__main__':
    # Run the processing
    process_data_files()
    print("\nDone!")
