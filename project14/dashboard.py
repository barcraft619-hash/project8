
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(page_title="Анализ клиентов", layout="wide")

st.title("День 8. Сегментация клиентов")

BASE = Path(__file__).resolve().parent
DATA = BASE / "day08" / "output"

rfm = pd.read_csv(DATA / "rfm_segments.csv")
summary = pd.read_csv(DATA / "segments.csv")

st.header("Фильтр сегментов")

segments = ["Все"] + sorted(rfm["segment"].unique().tolist())
selected = st.selectbox("Выберите сегмент", segments)

filtered = rfm if selected == "Все" else rfm[rfm["segment"] == selected]

st.metric("Количество клиентов", len(filtered))
st.metric("Выручка", round(filtered["monetary"].sum(), 2))

st.subheader("Таблица клиентов")
st.dataframe(filtered, use_container_width=True)

st.subheader("Количество клиентов по сегментам")
st.image(str(DATA / "segments_chart.png"))

st.subheader("График Recency - Monetary")
st.image(str(DATA / "recency_monetary.png"))

st.subheader("Общая статистика")
st.dataframe(summary, use_container_width=True)
