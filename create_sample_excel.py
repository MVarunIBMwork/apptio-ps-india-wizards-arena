#!/usr/bin/env python3
"""
Helper script to create sample Excel file from CSV data.
Run this after installing requirements.
"""

import pandas as pd
from pathlib import Path

# Read the CSV
csv_path = Path('sample_data/sample_apptio_export.csv')
df = pd.read_csv(csv_path)

# Write to Excel
excel_path = Path('sample_data/sample_apptio_export.xlsx')
df.to_excel(excel_path, sheet_name='Allocations', index=False)

print(f"✓ Created Excel file: {excel_path}")
print(f"  Rows: {len(df)}")
print(f"  Columns: {len(df.columns)}")

# Made with Bob
