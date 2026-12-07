
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "day08" / "output"
OUT.mkdir(parents=True, exist_ok=True)

s = pd.read_csv(BASE / "data/clean/sales.csv", parse_dates=["date"])

s = s[s["status"] == "paid"].copy()
s["revenue"] = s["price"] * s["quantity"]

if (s.groupby("order_id")["customer_id"].nunique() > 1).any():
    raise ValueError("Разные customer_id внутри заказа")

orders = s.groupby(["customer_id", "order_id"], as_index=False).agg(
    date=("date", "max"),
    amount=("revenue", "sum")
)

as_of = orders["date"].max() + pd.Timedelta(days=1)

rfm = orders.groupby("customer_id").agg(
    last=("date", "max"),
    frequency=("order_id", "nunique"),
    monetary=("amount", "sum")
)

rfm["recency"] = (as_of - rfm["last"]).dt.days
rfm = rfm.drop(columns="last")

RISK_DAYS = 90

def assign_segment(row):
    if row["recency"] <= 30:
        return "новый"
    elif row["recency"] > RISK_DAYS and row["frequency"] >= 2:
        return "в зоне риска"
    elif row["frequency"] >= 3:
        return "постоянный"
    return "прочий"

rfm["segment"] = rfm.apply(assign_segment, axis=1)

summary = rfm.groupby("segment").agg(
    customers=("segment", "count"),
    revenue=("monetary", "sum"),
    average_check=("monetary", "mean")
)

summary["revenue_share"] = summary["revenue"] / summary["revenue"].sum() * 100

rfm.to_csv(OUT / "rfm_segments.csv")
summary.to_csv(OUT / "segments.csv")

plt.figure(figsize=(8, 5))
rfm["segment"].value_counts().plot(kind="bar")
plt.title("Клиенты по сегментам")
plt.tight_layout()
plt.savefig(OUT / "segments_chart.png")
plt.close()

plt.figure(figsize=(8, 5))
sns.scatterplot(data=rfm, x="recency", y="monetary", hue="segment")
plt.title("Recency - Monetary")
plt.tight_layout()
plt.savefig(OUT / "recency_monetary.png")
plt.close()

assert rfm.index.is_unique
assert abs(rfm["monetary"].sum() - orders["amount"].sum()) < 0.01
assert abs(summary["revenue_share"].sum() - 100) < 0.01

print("Дата наблюдения:", as_of.date())
print(summary)
print("Всего клиентов:", len(rfm))
print("Все проверки пройдены!")
