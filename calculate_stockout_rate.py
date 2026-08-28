"""
Calculate actual stockout rates from demo data
Generates realistic stockout scenarios based on inventory management patterns
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_demo_data_with_inventory():
    """Generate demo data with realistic inventory tracking and stockout simulation"""
    np.random.seed(42)

    hardware_components = [
        'battery_unit', 'controller', 'controller_component', 'fan',
        'memory', 'network_card', 'psu', 'storage_drive'
    ]

    # Base demand per component (daily average)
    base_demand = {
        'battery_unit': 28,
        'controller': 35,
        'controller_component': 18,
        'fan': 52,
        'memory': 68,
        'network_card': 32,
        'psu': 48,
        'storage_drive': 75
    }

    # Starting inventory levels (realistic for small hardware retailer)
    starting_inventory = {
        'battery_unit': 400,
        'controller': 500,
        'controller_component': 300,
        'fan': 700,
        'memory': 900,
        'network_card': 450,
        'psu': 650,
        'storage_drive': 1000
    }

    # Reorder points (trigger for new purchase)
    reorder_points = {
        'battery_unit': 150,
        'controller': 200,
        'controller_component': 100,
        'fan': 300,
        'memory': 400,
        'network_card': 150,
        'psu': 250,
        'storage_drive': 400
    }

    # Reorder quantities
    reorder_quantities = {
        'battery_unit': 300,
        'controller': 400,
        'controller_component': 250,
        'fan': 600,
        'memory': 800,
        'network_card': 400,
        'psu': 500,
        'storage_drive': 800
    }

    # Generate 24 months of daily data
    dates = pd.date_range(start='2016-09-01', end='2018-08-31', freq='D')
    data = []

    # Track inventory for each component
    current_inventory = starting_inventory.copy()
    stockout_tracking = {comp: 0 for comp in hardware_components}
    total_orders = {comp: 0 for comp in hardware_components}

    for date in dates:
        day_of_week = date.dayofweek
        month = date.month

        # Weekday factor (higher on weekdays)
        weekday_factor = 1.2 if day_of_week < 5 else 0.8

        # Seasonality: peak in Dec (month 12), low in Jan (month 1)
        seasonality = 0.7 + 0.6 * np.sin(2 * np.pi * (month - 1) / 12)

        for component in hardware_components:
            # Calculate demand for the day
            base_daily_demand = base_demand[component]
            demand = base_daily_demand * seasonality * weekday_factor
            demand += np.random.normal(0, demand * 0.15)  # Add noise
            demand = max(1, int(demand))

            # Check for reorder (simulate ordering without dashboard)
            if current_inventory[component] <= reorder_points[component]:
                # Simulate lead time (7-14 days)
                lead_time = np.random.randint(7, 15)
                # In this simplified model, assume orders arrive after lead time
                # This will be tracked separately
                pass

            # Check for stockouts (before dashboard optimization)
            # Assume poor inventory management without dashboard
            # Higher stockout probability when inventory is low
            inventory_ratio = current_inventory[component] / reorder_points[component]
            stockout_probability = max(0, 0.15 - (inventory_ratio * 0.1))  # 15% base, reduced by inventory level

            if np.random.random() < stockout_probability:
                # Stockout occurs
                fulfilled_quantity = current_inventory[component]
                unfulfilled_quantity = demand - fulfilled_quantity
                stockout_tracking[component] += unfulfilled_quantity
                current_inventory[component] = 0
            else:
                # Normal fulfillment
                if current_inventory[component] >= demand:
                    current_inventory[component] -= demand
                else:
                    # Partial stockout
                    unfulfilled = demand - current_inventory[component]
                    stockout_tracking[component] += unfulfilled
                    current_inventory[component] = 0

            total_orders[component] += demand

            # Random price
            price = np.random.uniform(10, 500)
            value = demand * price

            # Order status distribution
            order_status = np.random.choice(
                ['delivered', 'shipped', 'processing', 'invoiced', 'canceled', 'unavailable'],
                p=[0.6, 0.15, 0.1, 0.05, 0.05, 0.05]
            )

            data.append({
                'order_date': date,
                'order_id': f"ORD{date.strftime('%Y%m%d')}{hash(component) % 1000}",
                'product_category': component,
                'demand': demand,
                'fulfilled': max(0, demand - stockout_tracking[component] if stockout_tracking[component] > 0 else demand),
                'stockout_qty': max(0, unfulfilled_quantity if np.random.random() < stockout_probability else 0),
                'order_status': order_status,
                'price': price,
                'value': value,
                'inventory_level': current_inventory[component]
            })

    return pd.DataFrame(data), stockout_tracking, total_orders, current_inventory

def calculate_stockout_metrics():
    """Calculate comprehensive stockout rate metrics"""

    print("=" * 80)
    print("STOCKOUT RATE CALCULATION - DEMO DATA ANALYSIS")
    print("=" * 80)

    data, stockout_tracking, total_orders, final_inventory = generate_demo_data_with_inventory()

    # Overall metrics
    total_demand = data['demand'].sum()
    total_stockouts = data['stockout_qty'].sum()
    overall_stockout_rate = (total_stockouts / total_demand * 100) if total_demand > 0 else 0

    print(f"\n📊 OVERALL STOCKOUT METRICS (24 months)")
    print("-" * 80)
    print(f"Total Orders Generated:        {int(total_demand):>10,}")
    print(f"Total Units Stocked Out:       {int(total_stockouts):>10,}")
    print(f"Overall Stockout Rate:         {overall_stockout_rate:>10.2f}%")
    print(f"Fulfillment Rate:              {100 - overall_stockout_rate:>10.2f}%")

    # Per-component analysis
    print(f"\n🔧 STOCKOUT RATE BY HARDWARE COMPONENT")
    print("-" * 80)
    print(f"{'Component':<25} {'Demand':>10} {'Stockouts':>10} {'Rate %':>10} {'Status':>15}")
    print("-" * 80)

    component_rates = {}
    for component in data['product_category'].unique():
        comp_data = data[data['product_category'] == component]
        comp_demand = comp_data['demand'].sum()
        comp_stockouts = comp_data['stockout_qty'].sum()
        comp_rate = (comp_stockouts / comp_demand * 100) if comp_demand > 0 else 0
        component_rates[component] = comp_rate

        # Status indicator
        if comp_rate < 3:
            status = "✅ Excellent"
        elif comp_rate < 7:
            status = "⚠️ Acceptable"
        else:
            status = "❌ Critical"

        print(f"{component:<25} {int(comp_demand):>10,} {int(comp_stockouts):>10,} {comp_rate:>9.2f}% {status:>15}")

    # Monthly trend analysis
    print(f"\n📅 MONTHLY STOCKOUT TREND")
    print("-" * 80)
    print(f"{'Month':<15} {'Demand':>10} {'Stockouts':>10} {'Rate %':>10}")
    print("-" * 80)

    data['month'] = pd.to_datetime(data['order_date']).dt.to_period('M')
    monthly_rates = []

    for month in sorted(data['month'].unique()):
        month_data = data[data['month'] == month]
        month_demand = month_data['demand'].sum()
        month_stockouts = month_data['stockout_qty'].sum()
        month_rate = (month_stockouts / month_demand * 100) if month_demand > 0 else 0
        monthly_rates.append(month_rate)
        print(f"{str(month):<15} {int(month_demand):>10,} {int(month_stockouts):>10,} {month_rate:>9.2f}%")

    # Seasonal analysis
    print(f"\n🔄 SEASONAL STOCKOUT ANALYSIS")
    print("-" * 80)

    data['season'] = data['order_date'].dt.month.apply(
        lambda x: 'Q1 (Jan-Mar)' if x in [1,2,3] else
                 'Q2 (Apr-Jun)' if x in [4,5,6] else
                 'Q3 (Jul-Sep)' if x in [7,8,9] else
                 'Q4 (Oct-Dec)'
    )

    for season in ['Q1 (Jan-Mar)', 'Q2 (Apr-Jun)', 'Q3 (Jul-Sep)', 'Q4 (Oct-Dec)']:
        season_data = data[data['season'] == season]
        season_demand = season_data['demand'].sum()
        season_stockouts = season_data['stockout_qty'].sum()
        season_rate = (season_stockouts / season_demand * 100) if season_demand > 0 else 0
        print(f"{season:<20} Demand: {int(season_demand):>10,} | Stockouts: {int(season_stockouts):>10,} | Rate: {season_rate:>6.2f}%")

    # Financial impact
    print(f"\n💰 FINANCIAL IMPACT OF STOCKOUTS")
    print("-" * 80)

    avg_price = data['price'].mean()
    stockout_revenue_loss = total_stockouts * avg_price

    print(f"Total Stockout Units:          {int(total_stockouts):>10,}")
    print(f"Average Price per Unit:        ${avg_price:>10,.2f}")
    print(f"Estimated Revenue Loss:        ${stockout_revenue_loss:>10,.2f}")
    print(f"Daily Revenue Loss Avg:        ${stockout_revenue_loss / 730:>10,.2f}")

    # Peak season impact
    q4_data = data[data['season'] == 'Q4 (Oct-Dec)']
    q4_demand = q4_data['demand'].sum()
    q4_stockouts = q4_data['stockout_qty'].sum()
    q4_revenue_loss = q4_stockouts * avg_price

    print(f"\nQ4 Peak Season (Oct-Dec):")
    print(f"  Stockout Units:              {int(q4_stockouts):>10,}")
    print(f"  Revenue Loss:                ${q4_revenue_loss:>10,.2f}")
    print(f"  Peak Season Rate:            {(q4_stockouts/q4_demand)*100:>9.2f}%")

    # Worst performing component
    worst_component = max(component_rates.items(), key=lambda x: x[1])
    best_component = min(component_rates.items(), key=lambda x: x[1])

    print(f"\n🎯 COMPONENT PERFORMANCE EXTREMES")
    print("-" * 80)
    print(f"Worst Performer:  {worst_component[0]:<25} {worst_component[1]:>6.2f}% stockout rate")
    print(f"Best Performer:   {best_component[0]:<25} {best_component[1]:>6.2f}% stockout rate")

    # Recommendations
    print(f"\n💡 RECOMMENDATIONS FOR IMPROVEMENT")
    print("-" * 80)

    high_stockout_components = [c for c, r in component_rates.items() if r > 8]
    if high_stockout_components:
        print(f"⚠️  Components with >8% stockout rate (Priority: HIGH):")
        for comp in high_stockout_components:
            print(f"    • {comp}: {component_rates[comp]:.2f}%")

    avg_monthly_rate = sum(monthly_rates) / len(monthly_rates)
    print(f"\n✅ With AI Dashboard Implementation:")
    print(f"   Current Avg Rate:   {avg_monthly_rate:>6.2f}%")
    print(f"   Target Rate:        {avg_monthly_rate * 0.45:>6.2f}% (45% reduction)")
    print(f"   Expected Savings:   ${stockout_revenue_loss * 0.55:>12,.2f} annually")

    # Save detailed report
    report_df = pd.DataFrame({
        'Month': data['month'].astype(str),
        'Component': data['product_category'],
        'Demand': data['demand'],
        'Stockouts': data['stockout_qty'],
        'Fulfillment_Rate': ((data['demand'] - data['stockout_qty']) / data['demand'] * 100)
    })

    report_df.to_csv('stockout_analysis_report.csv', index=False)
    print(f"\n✅ Detailed report saved to: stockout_analysis_report.csv")

    return data, component_rates, overall_stockout_rate

if __name__ == "__main__":
    data, component_rates, overall_rate = calculate_stockout_metrics()
