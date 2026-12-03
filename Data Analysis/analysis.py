import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "orders_clean.csv"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_FILE)
df["order_date"] = pd.to_datetime(df["order_date"])
delivered = df[df["order_status"] == "Delivered"].copy()

print("Total records:", len(df))
print("Delivered orders:", len(delivered))
print("Total delivered revenue:", delivered["order_total"].sum())
print("Average order value:", delivered["order_total"].mean())

#TOP 5 CATEGORIES BY REVENUE
category_revenue = (delivered.groupby("category")["order_total"].sum().sort_values(ascending=False))
top_5_categories = category_revenue.head(5)
print("\nTOP 5 CATEGORIES BY REVENUE")
print(top_5_categories.round(2))

#MONTH OVER MONTH REVENUE
delivered["month"] = delivered["order_date"].dt.month
monthly_revenue = (delivered.groupby("month")["order_total"].sum().sort_index())
print("\nMONTHLY REVENUE")
print(monthly_revenue.round(2))
mom_growth = monthly_revenue.pct_change() * 100
print("\nMONTH-OVER-MONTH GROWTH (%)")
print(mom_growth.round(2))

# WEEKEND VS WEEKDAY
delivered["day_type"] = np.where(delivered["order_date"].dt.dayofweek >= 5,"Weekend","Weekday")
weekday_analysis = delivered.groupby("day_type").agg(
    total_orders=("order_id", "count"),
    total_revenue=("order_total", "sum"),
    average_order_value=("order_total", "mean"))

# Count ALL calendar days in 2025, including days with zero orders
calendar = pd.date_range(start="2025-01-01",end="2025-12-31",freq="D")
calendar_days = {"Weekday": sum(calendar.dayofweek < 5),"Weekend": sum(calendar.dayofweek >= 5)}

# Calculate performance per calendar day
weekday_analysis["calendar_days"] = pd.Series(calendar_days)
weekday_analysis["avg_daily_revenue"] = (weekday_analysis["total_revenue"]/weekday_analysis["calendar_days"])
weekday_analysis["avg_daily_orders"] = (weekday_analysis["total_orders"]/weekday_analysis["calendar_days"])
print("\nWEEKDAY VS WEEKEND")
print(weekday_analysis.round(2))

category_revenue.to_csv("category_revenue.csv")
monthly_revenue.to_csv("monthly_revenue.csv")
weekday_analysis.to_csv("weekday_weekend.csv")

plt.figure(figsize=(10, 6))

top_5_categories.sort_values().plot(kind="barh",edgecolor="black")

plt.title("Biryani & Rice and Pizza Lead QuickBite's Revenue")
plt.xlabel("Delivered Revenue (₹)")
plt.ylabel("Food Category")

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "category_revenue.png", dpi=300)
plt.show()

plt.figure(figsize=(10, 6))

monthly_revenue.plot(kind="line",marker="o",linewidth=2)

plt.title("October Records the Highest Monthly Revenue")
plt.xlabel("Month (2025)")
plt.ylabel("Delivered Revenue (₹)")

plt.xticks(range(1, 13))
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_DIR / "monthly_revenue.png", dpi=300)
plt.show()
