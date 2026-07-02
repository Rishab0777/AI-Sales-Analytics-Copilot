"""
data/generate_sample_data.py
Generate a realistic sample sales dataset for testing the app.
Run: python data/generate_sample_data.py
"""

import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)

N = 2000
START = "2022-01-01"
END   = "2024-12-31"

dates = pd.date_range(START, END, freq="D")
order_dates = np.random.choice(dates, N)

regions = ["North", "South", "East", "West", "Central"]
categories = ["Technology", "Furniture", "Office Supplies", "Apparel", "Electronics"]
subcategories = {
    "Technology": ["Phones", "Laptops", "Accessories"],
    "Furniture": ["Chairs", "Tables", "Bookcases"],
    "Office Supplies": ["Paper", "Binders", "Labels"],
    "Apparel": ["Shirts", "Trousers", "Shoes"],
    "Electronics": ["Monitors", "Printers", "Cameras"],
}
segments = ["Consumer", "Corporate", "Home Office"]
products = [
    "Product A", "Product B", "Product C", "Product D", "Product E",
    "Product F", "Product G", "Product H", "Product I", "Product J",
]
customers = [f"Customer {i:03d}" for i in range(1, 51)]
states = [
    "California", "Texas", "New York", "Florida", "Illinois",
    "Ohio", "Pennsylvania", "Georgia", "Michigan", "Washington",
]

cat_arr = np.random.choice(categories, N)
sub_arr = [np.random.choice(subcategories[c]) for c in cat_arr]

base_price = np.random.lognormal(mean=4.5, sigma=1.0, size=N)
quantity   = np.random.randint(1, 20, N)
discount   = np.round(np.random.choice([0, 0.05, 0.10, 0.15, 0.20, 0.30], N), 2)
sales      = np.round(base_price * quantity * (1 - discount), 2)
profit     = np.round(sales * np.random.uniform(0.05, 0.35, N), 2)

df = pd.DataFrame({
    "Order Date": order_dates,
    "Region": np.random.choice(regions, N),
    "State": np.random.choice(states, N),
    "Segment": np.random.choice(segments, N),
    "Category": cat_arr,
    "Sub-Category": sub_arr,
    "Product Name": np.random.choice(products, N),
    "Customer Name": np.random.choice(customers, N),
    "Quantity": quantity,
    "Discount": discount,
    "Sales": sales,
    "Profit": profit,
})

df["Order Date"] = pd.to_datetime(df["Order Date"]).dt.strftime("%Y-%m-%d")
df = df.sort_values("Order Date").reset_index(drop=True)

out = Path(__file__).parent / "sample_sales_data.csv"
df.to_csv(out, index=False)
print(f"✅ Sample dataset written to {out} ({len(df):,} rows)")
