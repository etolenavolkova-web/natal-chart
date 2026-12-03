import streamlit as st
import matplotlib.pyplot as plt
from datetime import datetime
import numpy as np
import pandas as pd

# Настройка страницы
st.set_page_config(page_title="✨ Натальная карта", page_icon="🌙", layout="wide")

# Заголовок
st.title("✨ Натальная карта")
st.markdown("Персональный астрологический анализ")

# Пробуем импортировать kerykeion разными способами
try:
    from kerykeion import AstrologicalSubject
    st.sidebar.success("✅ Kerykeion загружен")
except ImportError as e1:
    try:
        from kerykeion.astrological_subject import AstrologicalSubject
        st.sidebar.success("✅ Kerykeion загружен (альтернативный импорт)")
    except ImportError as e2:
        st.error(f"❌ Не удалось загрузить kerykeion")
        st.error(f"Ошибка 1: {e1}")
        st.error(f"Ошибка 2: {e2}")
        st.stop()

# Боковая панель
st.sidebar.header("📅 Данные рождения")

name = st.sidebar.text_input("Имя", value="Дорогая")
birth_date = st.sidebar.date_input("Дата рождения", value=datetime(1990, 1, 1))
birth_time = st.sidebar.time_input("Время рождения", value=datetime.strptime("12:00", "%H:%M").time())

st.sidebar.subheader("📍 Место рождения")
city = st.sidebar.text_input("Город", value="Москва")
latitude = st.sidebar.number_input("Широта", value=55.7558, format="%.4f")
longitude = st.sidebar.number_input("Долгота", value=37.6173, format="%.4f")
timezone = st.sidebar.number_input("Часовой пояс (UTC)", value=3)

if st.sidebar.button("✨ Рассчитать карту"):
    with st.spinner("Рассчитываю натальную карту..."):
        try:
            subject = AstrologicalSubject(
                name,
                birth_date.year,
                birth_date.month,
                birth_date.day,
                birth_time.hour,
                birth_time.minute,
                city,
                longitude,
                latitude,
                timezone,
                False
            )
            
            planets_data = []
            for planet in subject.planets_list:
                planets_data.append({
                    'Планета': planet.name,
                    'Знак': planet.sign,
                    'Градус': round(float(planet.sign_lon), 2),
                    'Дом
