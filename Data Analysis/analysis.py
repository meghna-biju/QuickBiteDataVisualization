import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ANALYSIS_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "orders_clean.csv"
OUTPUT_DIR = ANALYSIS_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(DATA_FILE)
df["order_date"] = pd.to_datetime(df["order_date"])
delivered = df[df["order_status"] == "Delivered"].copy()

print("Total records:", len(df))
print("Delivered orders:", len(delivered))
print("Total delivered revenue:", delivered["order_total"].sum())
print("Average order value:", delivered["order_total"].mean())

# TOP 5 CATEGORIES BY REVENUE
category_revenue = (
    delivered.groupby("category")["order_total"]
    .sum()
    .sort_values(ascending=False)
)
top_5_categories = category_revenue.head(5)

print("\\nTOP 5 CATEGORIES BY REVENUE")
print(top_5_categories.round(2))

# MONTH-OVER-MONTH REVENUE
delivered["month"] = delivered["order_date"].dt.month
monthly_revenue = (
    delivered.groupby("month")["order_total"]
    .sum()
    .sort_index()
)

print("\\nMONTHLY REVENUE")
print(monthly_revenue.round(2))

mom_growth = monthly_revenue.pct_change() * 100
print("\\nMONTH-OVER-MONTH GROWTH (%)")
print(mom_growth.round(2))

# WEEKEND VS WEEKDAY
delivered["day_type"] = np.where(
    delivered["order_date"].dt.dayofweek >= 5,
    "Weekend",
    "Weekday"
)

weekday_analysis = delivered.groupby("day_type").agg(
    total_orders=("order_id", "count"),
    total_revenue=("order_total", "sum"),
    average_order_value=("order_total", "mean")
)

# Include every calendar day in 2025, even days with zero delivered orders.
calendar = pd.date_range("2025-01-01", "2025-12-31", freq="D")
calendar_days = {
    "Weekday": int((calendar.dayofweek < 5).sum()),
    "Weekend": int((calendar.dayofweek >= 5).sum())
}

weekday_analysis["calendar_days"] = weekday_analysis.index.map(calendar_days)
weekday_analysis["avg_daily_revenue"] = (
    weekday_analysis["total_revenue"] / weekday_analysis["calendar_days"]
)
weekday_analysis["avg_daily_orders"] = (
    weekday_analysis["total_orders"] / weekday_analysis["calendar_days"]
)

print("\\nWEEKDAY VS WEEKEND")
print(weekday_analysis.round(2))

# Save CSV summaries beside this script.
category_revenue.to_csv(ANALYSIS_DIR / "category_revenue.csv")
monthly_revenue.to_csv(ANALYSIS_DIR / "monthly_revenue.csv")
weekday_analysis.to_csv(ANALYSIS_DIR / "weekday_weekend.csv")

# CHART 1: TOP 5 CATEGORIES BY REVENUE
plt.figure(figsize=(10, 6))
top_5_categories.sort_values().plot(kind="barh", edgecolor="black")
plt.title("Biryani & Rice and Pizza Lead QuickBite's Revenue")
plt.xlabel("Delivered Revenue (₹)")
plt.ylabel("Food Category")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "category_revenue.png", dpi=300)
plt.close()

# CHART 2: MONTHLY REVENUE TREND
plt.figure(figsize=(10, 6))
monthly_revenue.plot(kind="line", marker="o", linewidth=2)
plt.title("October Records the Highest Monthly Revenue")
plt.xlabel("Month (2025)")
plt.ylabel("Delivered Revenue (₹)")
plt.xticks(range(1, 13))
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "monthly_revenue.png", dpi=300)
plt.close()
