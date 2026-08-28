import pandas as pd
import numpy as np
import holidays
from pathlib import Path
from datetime import datetime
from typing import Tuple

class DataProcessor:
    def __init__(self, holiday_country='BR', holiday_years=None):
        self.holiday_country = holiday_country
        self.holiday_years = holiday_years or [2016, 2017, 2018, 2019, 2020]
        self.holidays = self._setup_holidays()

    def _setup_holidays(self):
        br_holidays = holidays.country_holidays(self.holiday_country, years=self.holiday_years, observed=False)
        br_holidays[datetime(2017, 11, 24)] = 'Black Friday'
        br_holidays[datetime(2018, 11, 23)] = 'Black Friday'
        return br_holidays

    def load_data(self, orders_path, order_items_path, products_path, category_trans_path=None):
        orders_df = pd.read_csv(orders_path)
        order_items_df = pd.read_csv(order_items_path)
        products_df = pd.read_csv(products_path)

        if category_trans_path and Path(category_trans_path).exists():
            category_trans_df = pd.read_csv(category_trans_path)
            products_df = products_df.merge(category_trans_df, on='product_category_name', how='left')

        return orders_df, order_items_df, products_df

    def preprocess_orders(self, orders_df, filter_status=None):
        if filter_status:
            orders_df = orders_df[orders_df['order_status'] == filter_status].copy()
        orders_df.drop(['order_status'], axis=1, inplace=True)
        return orders_df

    def merge_data(self, orders_df, order_items_df, products_df):
        cols_to_select = [
            'order_purchase_timestamp', 'order_id', 'seller_id', 'product_id',
            'product_category_name_english', 'order_item_id', 'price', 'freight_value'
        ]
        data_df = orders_df.merge(order_items_df, on='order_id').merge(products_df, on='product_id')[cols_to_select]

        data_df = data_df.rename(columns={
            'order_purchase_timestamp': 'order_date',
            'product_category_name_english': 'product_category',
            'order_item_id': 'quantity'
        })

        data_df['value'] = (data_df['price'] + data_df['freight_value']) * data_df['quantity']
        data_df.drop(['price', 'freight_value', 'quantity'], axis=1, inplace=True)
        data_df['order_date'] = pd.to_datetime(data_df['order_date'])
        data_df.dropna(inplace=True)

        return data_df

    def merge_categories(self, df):
        category_map = {
            'home_appliances_2': 'home_appliances',
            'home_comfort_2': 'home_comfort',
            'home_confort': 'home_comfort'
        }
        df['product_category'] = df['product_category'].map(lambda x: category_map.get(x, x))
        return df

    def add_holiday_indicator(self, df):
        df['is_holiday'] = df['order_date'].apply(lambda x: 1 if x.date() in self.holidays else 0)
        return df

    def filter_categories(self, df, keep_categories=None):
        if keep_categories is None:
            keep_categories = [
                'battery_unit', 'controller', 'controller_component', 'fan',
                'memory', 'network_card', 'psu', 'storage_drive'
            ]
        df = df[df['product_category'].isin(keep_categories)].copy()
        return df

    def prepare_daily_sales(self, data_df):
        sales_df = data_df[['order_date', 'is_holiday', 'value']].copy()
        sales_df.set_index('order_date', inplace=True)
        sales_df.rename({'value': 'sales'}, axis=1, inplace=True)
        sales_df.sort_index(inplace=True)
        sales_df = sales_df.resample('D').sum()
        sales_df.dropna(inplace=True)
        return sales_df

    def prepare_category_demand(self, data_df):
        x = data_df.reset_index().rename({'order_date': 'order_ts'}, axis=1)
        x['order_date'] = x['order_ts'].dt.date

        category_demand = x.groupby(['order_date', 'product_category', 'is_holiday']).size().reset_index()
        category_demand.rename({0: 'demand'}, axis=1, inplace=True)
        category_demand['order_date'] = pd.to_datetime(category_demand['order_date'])
        category_demand.set_index('order_date', inplace=True)

        # Keep only categories with sufficient data
        category_counts = category_demand['product_category'].value_counts()
        useful_categories = category_counts[category_counts > 50].index.tolist()
        category_demand = category_demand[category_demand['product_category'].isin(useful_categories)]

        # Pivot to wide format
        category_tab_df = pd.pivot_table(category_demand, index=category_demand.index,
                                         columns='product_category', values='demand', aggfunc='sum')
        category_tab_df['is_holiday'] = category_demand[~category_demand.index.duplicated()]['is_holiday']
        category_tab_df.fillna(0, inplace=True)
        category_tab_df = category_tab_df.resample('D').sum()

        return category_tab_df

    def load_spare_parts_data(self, filepath):
        df = pd.read_csv(filepath)
        if 'date' not in df.columns and 'value' not in df.columns:
            raise ValueError("CSV must contain 'date' and 'value' columns")
        return df

    def preprocess_spare_parts(self, df):
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df.sort_values('date', inplace=True)
        df['is_holiday'] = 0
        df.dropna(subset=['value'], inplace=True)
        return df

    def prepare_daily_sales_spare_parts(self, df):
        df = df[['date', 'value']].copy()
        df.set_index('date', inplace=True)
        df = df.resample('D').sum()
        df.rename(columns={'value': 'sales'}, inplace=True)
        if 'is_holiday' in df.columns:
            df = df[['sales', 'is_holiday']]
        else:
            df['is_holiday'] = 0
        return df

    def prepare_category_demand_spare_parts(self, df):
        if 'Category' not in df.columns:
            return None
        df = df[['date', 'value', 'Category']].copy()
        df.set_index('date', inplace=True)
        category_demand = df.reset_index().groupby([df.index, 'Category']).size().reset_index()
        if len(category_demand) == 0:
            return None
        return category_demand
