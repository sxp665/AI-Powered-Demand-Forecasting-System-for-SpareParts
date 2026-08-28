"""
Visualize real spare parts data from CSV
"""

import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

# Load the CSV
data_path = Path("Dataset/spare_parts_planning_data_Master_Sparing_Data.csv")

if not data_path.exists():
    print(f"File not found: {data_path}")
    exit(1)

print("Loading data...")
df = pd.read_csv(data_path)

print(f"✓ Loaded {len(df):,} rows")
print(f"\nColumns: {list(df.columns)}")

# Analyze categories
print(f"\n" + "=" * 60)
print("CATEGORY ANALYSIS")
print("=" * 60)

# Calculate statistics by category
category_stats = df.groupby('Category').agg({
    'Historical_Demand_Past_30D': 'sum',
    'Installed_Base_Qty': 'sum',
    'Current_Inventory_On_Hand': 'sum',
    'Category': 'count'  # Count of records
}).rename(columns={'Category': 'Count'})

category_stats = category_stats.sort_values('Historical_Demand_Past_30D', ascending=False)

print("\nSpare Parts Categories (sorted by 30-day historical demand):")
print("-" * 60)
print(f"{'Category':<25} {'30D Demand':>12} {'Installed Base':>15} {'Count':>8}")
print("-" * 60)

for category, row in category_stats.iterrows():
    print(f"{category:<25} {row['Historical_Demand_Past_30D']:>12.0f} {row['Installed_Base_Qty']:>15.0f} {row['Count']:>8.0f}")

print("-" * 60)
print(f"{'TOTAL':<25} {category_stats['Historical_Demand_Past_30D'].sum():>12.0f} {category_stats['Installed_Base_Qty'].sum():>15.0f} {category_stats['Count'].sum():>8.0f}")

# Create visualizations
print("\n" + "=" * 60)
print("Creating visualizations...")
print("=" * 60)

# Chart 1: Total Units by Category (Historical Demand)
fig1 = go.Figure(data=[
    go.Bar(
        x=category_stats.index,
        y=category_stats['Historical_Demand_Past_30D'].values,
        marker=dict(
            color=category_stats['Historical_Demand_Past_30D'].values,
            colorscale='Viridis',
            showscale=False
        ),
        text=category_stats['Historical_Demand_Past_30D'].values.astype(int),
        textposition='outside'
    )
])

fig1.update_layout(
    title='Total Units by Category (Historical Demand - Past 30 Days)',
    xaxis_title='Category',
    yaxis_title='Units',
    height=500,
    template='plotly_white',
    font=dict(size=12)
)

fig1.write_html("chart_real_data_by_category.html")
print("✓ Created: chart_real_data_by_category.html")

# Chart 2: Installed Base Quantity by Category
fig2 = go.Figure(data=[
    go.Bar(
        x=category_stats.index,
        y=category_stats['Installed_Base_Qty'].values,
        marker=dict(
            color=category_stats['Installed_Base_Qty'].values,
            colorscale='Viridis',
            showscale=False
        ),
        text=category_stats['Installed_Base_Qty'].values.astype(int),
        textposition='outside'
    )
])

fig2.update_layout(
    title='Installed Base Quantity by Category',
    xaxis_title='Category',
    yaxis_title='Units',
    height=500,
    template='plotly_white',
    font=dict(size=12)
)

fig2.write_html("chart_installed_base_by_category.html")
print("✓ Created: chart_installed_base_by_category.html")

# Chart 3: Current Inventory by Category
fig3 = go.Figure(data=[
    go.Bar(
        x=category_stats.index,
        y=category_stats['Current_Inventory_On_Hand'].values,
        marker=dict(
            color=category_stats['Current_Inventory_On_Hand'].values,
            colorscale='Viridis',
            showscale=False
        ),
        text=category_stats['Current_Inventory_On_Hand'].values.astype(int),
        textposition='outside'
    )
])

fig3.update_layout(
    title='Current Inventory On Hand by Category',
    xaxis_title='Category',
    yaxis_title='Units',
    height=500,
    template='plotly_white',
    font=dict(size=12)
)

fig3.write_html("chart_current_inventory_by_category.html")
print("✓ Created: chart_current_inventory_by_category.html")

print("\n" + "=" * 60)
print("✓ Analysis complete!")
print("=" * 60)

# Summary statistics
print(f"\nDATASET SUMMARY:")
print(f"  • Total Records: {len(df):,}")
print(f"  • Unique Categories: {df['Category'].nunique()}")
print(f"  • Total Historical Demand (30D): {category_stats['Historical_Demand_Past_30D'].sum():,.0f} units")
print(f"  • Total Installed Base: {category_stats['Installed_Base_Qty'].sum():,.0f} units")
print(f"  • Total Current Inventory: {category_stats['Current_Inventory_On_Hand'].sum():,.0f} units")
print(f"\nTop 3 Categories by Demand:")
for i, (cat, demand) in enumerate(category_stats['Historical_Demand_Past_30D'].head(3).items(), 1):
    pct = (demand / category_stats['Historical_Demand_Past_30D'].sum()) * 100
    print(f"  {i}. {cat}: {demand:.0f} units ({pct:.1f}%)")
