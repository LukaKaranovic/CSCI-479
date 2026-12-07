"""
Author: Luka Karanovic
Course: CSCI 479
Date: November 28, 2026

This file carries out the process of exploring the Analytical Base Table (ABT) for my CSCI 479 final project.
The exploration performed was done in order to understand the data better and to identify any potential issues or patterns that may affect the modeling process. 

The exploration includes:
1. Metadata Analysis: Checking the structure of the dataset, including column names, data types, and the number of non-null values.
2. Missing Attribute Analysis: Identifying any missing values in the dataset and calculating the percentage of missing values for each attribute.
3. Categorical Attribute Analysis:
   - For non-numeric attributes, we will find the total number of unique values, the date range, and the top 10 most frequent values.
4. Numeric Attribute Analysis:
   - For numeric attributes with less than or equal to 5 unique values, we will find the total number of unique values and their frequency.
   - For numeric attributes with more than 5 unique values, we will find the range, min, max, average, and the three most frequent values.
5. Temporal Distribution of Wildfires: Analyzing the distribution of wildfires over time
"""
import sys

# Redirect stdout to file.
sys.stdout = open('eda_results.txt', 'w')

# First, we import the required Python libraries and load the dataset. We will be working with the `us_wildfire_abt.csv` file.

import pandas as pd
import numpy as np

# Load the CSV file into a pandas DataFrame
    # header=0 tells pandas that the first row contains column names
df = pd.read_csv('us_wildfire_abt.csv', header=0)

print("View first 5 rows of the DataFrame to ensure it loaded correctly.")
print('=' * 80)

print(df.head())

 
print("\n=== Metadata Analysis ===\n")

# We will now check for basic information about our table:
# - For each column: 
#     - the name
#     - the data type stored in the column
#     - the data item count (number of non-null values)


# Check basic info (row count, non-null counts, and data types)
df.info()

print('=' * 80)

 
print("\n=== Missing Attribute Analysis ===\n")

# For each attribute, we will find:
# - Count of missing values
# - The percentage of missing values

# Check the exact count of missing values per column
print("# of Missing Values per Column:")
missing_counts = df.isnull().sum()
for col, count in missing_counts.items():
    print(f"{col:<25} | {count}")

print("-" * 40) 

# Calculate the percentage of missing values (if any)
print("Missing Percentage per Column:")
missing_percentage = (df.isnull().sum() / len(df)) * 100
for col, pct in missing_percentage.items():

    print(f"{col:<25} | {pct:.2f}%")

 
print("\n=== Analyzing Categorical Attributes ===\n")

# For each non-numeric attribute (such as `datetime`), our goal in this section is to find:
# 1. The total number of unique values appearing under this attribute.
# 2. The date range (earliest and latest observation) and annual distribution of all observations.
# 3. The top 10 most frequent dates and how many times each one appears in the dataset.

# Loop through all columns that are stored as objects (strings/dates)
for col in df.select_dtypes(include=['object', 'category']).columns:
    print(f"=== Attribute: {col} ===")
    
    # Find the number of unique values
    cardinality = df[col].nunique()
    print(f"Number of unique dates: {cardinality}")
    
    # Parse datetime to inspect overall range and yearly sample counts
    parsed_dates = pd.to_datetime(df[col])
    print(f"Date Span: {parsed_dates.min().strftime('%Y-%m-%d')} to {parsed_dates.max().strftime('%Y-%m-%d')}")
    
    print("\nTotal Observations per Year:")
    print(f"{'Year':<35} | Frequency")
    print("-" * 50)
    year_counts = parsed_dates.dt.year.value_counts().sort_index()
    for yr, freq in year_counts.items():
        print(f"{yr:<35} | {freq}")
    
    # Get top 10 most frequent dates and their frequency counts
    print("\nTop 10 Most Frequent Dates:")
    print(f"{'Value':<35} | Frequency")
    print("-" * 50) 
    counts = df[col].value_counts().head(10)
    
    for val, freq in counts.items():
        print(f"{val:<35} | {freq}")
    print("=" * 80) 

 
print("\n=== Analyzing Numeric Attributes ===\n")

# Note: We exclude `sample_id` from analysis because it is a unique row identifier.

# For any numeric attribute with less than or equal to 5 unique values (such as the binary `Wildfire` target), we will find:
# 1. The total number of unique values appearing under this attribute.
# 2. The exact list of unique values and how many times each one appears in the dataset (their frequency).


# For any numeric attribute with more than 5 unique values, we will find:
# 1. Range, Min, and Max: The smallest value, largest value, and the span between them.
# 2. Average: The arithmetic mean.
# 3. Three Most Frequent Values: The three most common values in that column and how many times they appear.

# Loop through all columns that contain numbers (excluding unique row identifier 'sample_id')
numeric_cols = [col for col in df.select_dtypes(include=[np.number]).columns if col != 'sample_id']

for col in numeric_cols:
    print(f"=== Attribute: {col} ===")

    # If numerical field has more than 5 unique values, treat as continuous
    if df[col].nunique() > 5:
        min_val = df[col].min()
        max_val = df[col].max()
        range_val = max_val - min_val
        print(f"Range: {range_val:.3f} (Min: {min_val}, Max: {max_val})")
        
        avg_val = df[col].mean()
        print(f"Average: {avg_val:.3f}")
        
        top_three = df[col].value_counts().head(3) # Fetch top 3 rows
        print(f"Top {len(top_three)} most frequent values:")
        for val, freq in top_three.items():
            print(f"{val:<15} | {freq}")
    else:
        cardinality = df[col].nunique()
        print(f"Number of categories: {cardinality}")
        
        print(f"{'Value':<35} | Frequency")
        print("-" * 50) 
        counts = df[col].value_counts()
        
        for val, freq in counts.items():
            print(f"{val:<35} | {freq}")

    print("=" * 80)

 
print("\n=== Temporal Distribution of Wildfires (Year & Month) ===\n")

# In this section, we filter for positive wildfire ignitions (`Wildfire == 1`) and use `datetime` to find:
# 1. The total number of wildfires per year (chronological) and the top 3 years with the most wildfires.
# 2. The total number of wildfires per calendar month (January through December) and the top 3 peak wildfire months.

# Parse datetime column and filter for positive wildfire events
df['datetime'] = pd.to_datetime(df['datetime'])
wildfires_df = df[df['Wildfire'] == 1]

print("=== Wildfires by Year ===")
wildfires_by_year = wildfires_df['datetime'].dt.year.value_counts().sort_index()

print(f"{'Year':<20} | Wildfire Count")
print("-" * 40)
for yr, freq in wildfires_by_year.items():
    print(f"{yr:<20} | {freq}")

# Top 3 years with the most wildfires
top_3_years = wildfires_by_year.sort_values(ascending=False).head(3)
print(f"\nTop {len(top_3_years)} Years with Most Wildfires:")
for yr, freq in top_3_years.items():
    print(f"{yr:<20} | {freq}")

print("=" * 80)

print("=== Wildfires by Month ===")
wildfires_by_month = wildfires_df['datetime'].dt.month.value_counts().sort_index()

# Map month numbers (1-12) to month names
month_names = {
    1: 'January', 2: 'February', 3: 'March', 4: 'April',
    5: 'May', 6: 'June', 7: 'July', 8: 'August',
    9: 'September', 10: 'October', 11: 'November', 12: 'December'
}

print(f"{'Month':<20} | Wildfire Count")
print("-" * 40)
for month_num, freq in wildfires_by_month.items():
    print(f"{month_names[month_num]:<20} | {freq}")

# Top 3 months with the most wildfires
top_3_months = wildfires_by_month.sort_values(ascending=False).head(3)
print(f"\nTop {len(top_3_months)} Months with Most Wildfires:")
for month_num, freq in top_3_months.items():
    print(f"{month_names[month_num]:<20} | {freq}")

print("=" * 80)