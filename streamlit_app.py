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
                    'Дом': planet.house
                })
            
            st.success(f"✅ Карта рассчитана для {name}!")
            
            st.subheader("🪐 Положения планет")
            df = pd.DataFrame(planets_data)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            st.subheader("🎡 Колесо натальной карты")
            
            fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(aspect="equal"))
            
            circle_outer = plt.Circle((0, 0), 1, fill=False, color='navy', linewidth=2)
            circle_inner = plt.Circle((0, 0), 0.7, fill=False, color='navy', linewidth=1)
            ax.add_patch(circle_outer)
            ax.add_patch(circle_inner)
            
            signs = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"]
            for i, sign in enumerate(signs):
                angle = np.radians(30 * i - 15)
                x = 0.85 * np.cos(angle)
                y = 0.85 * np.sin(angle)
                ax.text(x, y, sign, ha='center', va='center', fontsize=20, color='navy')
            
            planet_symbols = {
                'Sun': '☉', 'Moon': '☽', 'Mercury': '☿', 'Venus': '♀',
                'Mars': '♂', 'Jupiter': '♃', 'Saturn': '♄', 'Uranus': '♅',
                'Neptune': '♆', 'Pluto': '♇'
            }
            
            for planet in planets_data:
                if planet['Планета'] in planet_symbols:
                    angle = np.radians(planet['Градус'] - 90)
                    x = 0.5 * np.cos(angle)
                    y = 0.5 * np.sin(angle)
                    ax.text(x, y, planet_symbols[planet['Планета']], 
                           ha='center', va='center', fontsize=16, color='darkred')
            
            ax.set_xlim(-1.2, 1.2)
            ax.set_ylim(-1.2, 1.2)
            ax.axis('off')
            
            st.pyplot(fig)
            
            st.subheader("📖 Краткая интерпретация")
            
            sun = next((p for p in planets_data if p['Планета'] == 'Sun'), None)
            moon = next((p for p in planets_data if p['Планета'] == 'Moon'), None)
            
            if sun and moon:
                st.markdown(f"""
                **☉ Солнце в {sun['Знак']}** — ваша основная энергия и жизненная сила.
                
                **☽ Луна в {moon['Знак']}** — ваш эмоциональный мир и интуиция.
                
                *Для полного анализа обратитесь к профессиональному астрологу.*
                """)
            
        except Exception as e:
            st.error(f"❌ Ошибка при расчете: {str(e)}")
            import traceback
            st.code(traceback.format_exc())

st.sidebar.markdown("---")
st.sidebar.markdown("Сделано с ❤️ для любимой")
