# 1. Mostly yes. Q1 and Q4 are clear because the top bar is highlighted. For Q2 and Q3, the titles should state the finding 
# 2. South drove $610,185.68 in revenue, which is 28.6% above the average region. December was the peak month at $200,429.03, which is 25.9% above the monthly average.
# The median order is $145.00 and the mean is $412.76. The data is right-skewed, so the median is the better measure.
# 3. Fixing the file paths was the hardest part.



import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BLUE = "#257de0"
DARK_BLUE = "#1757ac"
os.makedirs("charts", exist_ok=True)

df = pd.read_csv("data/clean_sales.csv")
df["order_date"] = pd.to_datetime(df["order_date"])


# Q1: Revenue by region
# Business question: Which region brings in the most total revenue?

region_rev = (df.groupby("region")["revenue"].sum()
                .reset_index()
                .sort_values("revenue", ascending=False))

colors = [DARK_BLUE] + [BLUE] * (len(region_rev) - 1)
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(region_rev["region"], region_rev["revenue"], color=colors)
ax.set_title("Total Revenue by Region")
ax.set_xlabel("Region")
ax.set_ylabel("Total revenue ($)")
plt.tight_layout()
plt.savefig("charts/q1_revenue_by_region.png", dpi=150)
plt.show()

top = region_rev.iloc[0]
print(f"{top['region']} is the top region with ${top['revenue']:,.2f} in total revenue.")


# Q2: Monthly revenue trend
# Business question: Which month is our peak season for revenue?

df["month"] = df["order_date"].dt.month
monthly = df.groupby("month")["revenue"].sum().reindex(range(1, 13), fill_value=0)

month_names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
avg = monthly.mean()
peak_month = monthly.idxmax()
pct_above = (monthly.max() - avg) / avg * 100

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(monthly.index, monthly.values, color=BLUE, marker="o")
ax.set_xticks(range(1, 13))
ax.set_xticklabels(month_names)
ax.set_title("Total Revenue by Month")
ax.set_xlabel("Month")
ax.set_ylabel("Total revenue ($)")
plt.tight_layout()
plt.savefig("charts/q2_monthly_trend.png", dpi=150)
plt.show()

print(f"{month_names[peak_month-1]} is the peak month at ${monthly.max():,.2f}, "
      f"{pct_above:.1f}% above the monthly average.")


# Q3: Order size distribution
# Business question: What does a typical order look like?

fig, ax = plt.subplots(figsize=(9, 5))
ax.hist(df["revenue"], bins=20, color=BLUE, edgecolor="white")
ax.set_title("Distribution of Order Size")
ax.set_xlabel("Order revenue ($)")
ax.set_ylabel("Number of orders")
plt.tight_layout()
plt.savefig("charts/q3_order_distribution.png", dpi=150)
plt.show()

print(f"Median order size: ${df['revenue'].median():,.2f}")
print(f"Mean order size:   ${df['revenue'].mean():,.2f}")

skew = df["revenue"].skew()
if skew > 0.5:
    print("The distribution is right-skewed, so a few large orders inflate the mean "
          "and the median is the better measure of a typical order.")
elif skew < -0.5:
    print("The distribution is left-skewed, so a few small orders drag down the mean "
          "and the median is the better measure of a typical order.")
else:
    print("The distribution is approximately symmetric, so the mean and median are "
          "close and either is a fair measure of a typical order.")


# Q4: Average daily revenue by day of week
# Business question: Which day of the week brings in the most revenue,
# so a manager knows when to add staff and when to run promotions?

# Chart type: a bar chart, because it compares one number across seven
# separate categories. Days stay in calendar order so the weekday vs.
# weekend pattern is easy to see; a line chart would wrongly imply a
# continuous trend between unrelated days.
daily = df.groupby(df["order_date"].dt.normalize())["revenue"].sum()
day_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
by_dow = daily.groupby(daily.index.day_name()).mean().reindex(day_order)

best_day = by_dow.idxmax()
colors = [DARK_BLUE if d == best_day else BLUE for d in day_order]

fig, ax = plt.subplots(figsize=(9, 5))
ax.bar([d[:3] for d in day_order], by_dow.values, color=colors)
ax.set_title("Average Daily Revenue by Day of Week")
ax.set_xlabel("Day of week")
ax.set_ylabel("Average revenue per day ($)")
plt.tight_layout()
plt.savefig("charts/q4_custom.png", dpi=150)
plt.show()

print(f"{best_day} is the strongest day at ${by_dow.max():,.2f} in revenue per day on average.")


# Exercise 5: Seaborn version of Q3
# Business question: What does a typical order look like?

fig, ax = plt.subplots(figsize=(9, 5))
sns.histplot(data=df, x="revenue", bins=20, kde=True, color=BLUE, ax=ax)
ax.set_title("Distribution of Order Size (Seaborn)")
ax.set_xlabel("Order revenue ($)")
ax.set_ylabel("Number of orders")
plt.tight_layout()
plt.savefig("charts/q3_order_distribution_seaborn.png", dpi=150)
plt.show()

# Difference: Seaborn shows more with less code. kde=True adds a smooth
# density curve over the bars, which makes the skew easier to see; doing
# that in matplotlib would need a separate calculation and a second plot.


# Exercise 6: Multiple aggregations
# Business question: Which region places the most orders, and which
# spends the most per order?

region_stats = df.groupby("region").agg(
    total_revenue=("revenue", "sum"),
    order_count=("revenue", "count"),
)
region_stats["avg_order_value"] = region_stats["total_revenue"] / region_stats["order_count"]
print(region_stats)