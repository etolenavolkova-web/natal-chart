# -*- coding: utf-8 -*-
"""Натальная карта · Kerykeion v6 (Swiss Ephemeris) + Streamlit"""
import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime, time as dtime
import pandas as pd

from kerykeion import AstrologicalSubjectFactory, ChartDataFactory, ChartDrawer

st.set_page_config(page_title="Натальная карта", page_icon="🌙", layout="wide")

# ---------------- Настройки расчёта ----------------
ACTIVE_POINTS = [
    "Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn",
    "Uranus", "Neptune", "Pluto",
    "Mean_North_Lunar_Node", "True_North_Lunar_Node",
    "Mean_South_Lunar_Node", "True_South_Lunar_Node",
    "Chiron", "Mean_Lilith",
    "Ascendant", "Medium_Coeli", "Descendant", "Imum_Coeli",
]
ACTIVE_ASPECTS = [
    {"name": "conjunction", "orb": 10}, {"name": "opposition", "orb": 10},
    {"name": "trine", "orb": 8}, {"name": "sextile", "orb": 6},
    {"name": "square", "orb": 5}, {"name": "quintile", "orb": 1},
]

# ---------------- Русские словари ----------------
SIGNS = {"Ari": "Овен", "Tau": "Телец", "Gem": "Близнецы", "Can": "Рак",
         "Leo": "Лев", "Vir": "Дева", "Lib": "Весы", "Sco": "Скорпион",
         "Sag": "Стрелец", "Cap": "Козерог", "Aqu": "Водолей", "Pis": "Рыбы"}
PLANETS = {"Sun": "Солнце", "Moon": "Луна", "Mercury": "Меркурий", "Venus": "Венера",
           "Mars": "Марс", "Jupiter": "Юпитер", "Saturn": "Сатурн", "Uranus": "Уран",
           "Neptune": "Нептун", "Pluto": "Плутон",
           "Mean_North_Lunar_Node": "Сев. узел (средний)", "True_North_Lunar_Node": "Сев. узел (истинный)",
           "Mean_South_Lunar_Node": "Юж. узел (средний)", "True_South_Lunar_Node": "Юж. узел (истинный)",
           "Chiron": "Хирон", "Mean_Lilith": "Лилит",
           "Ascendant": "Асцендент", "Medium_Coeli": "Середина неба (MC)",
           "Descendant": "Десцендент", "Imum_Coeli": "Надир (IC)"}
HOUSE_NUM = {"First_House": 1, "Second_House": 2, "Third_House": 3, "Fourth_House": 4,
             "Fifth_House": 5, "Sixth_House": 6, "Seventh_House": 7, "Eighth_House": 8,
             "Ninth_House": 9, "Tenth_House": 10, "Eleventh_House": 11, "Twelfth_House": 12}
ASPECTS_RU = {"conjunction": ("Соединение", "☌"), "opposition": ("Оппозиция", "☍"),
              "trine": ("Трин", "△"), "sextile": ("Секстиль", "⚹"),
              "square": ("Квадрат", "□"), "quintile": ("Квинтиль", "Q")}
MOON_PHASES_RU = {"New Moon": "Новолуние", "Waxing Crescent": "Растущий серп",
                  "First Quarter": "Первая четверть", "Waxing Gibbous": "Растущая Луна",
                  "Full Moon": "Полнолуние", "Waning Gibbous": "Убывающая Луна",
                  "Last Quarter": "Последняя четверть", "Waning Crescent": "Убывающий серп"}

SUN_TEXTS = {
    "Ari": "В вас живёт первопроходец: смелость, прямота и умение зажигать других. Ваша сила — в действии, а не в ожидании.",
    "Tau": "Ваша сила — в спокойной устойчивости. Вы умеете создавать красоту, уют и ценность, которая остаётся надолго.",
    "Gem": "Ваше солнце питается любопытством. Лёгкость, слово и обмен идеями — ваш способ быть живой и вдохновлять.",
    "Can": "Вы светите через заботу и глубину чувств. Дом, близкие и память — источники вашей настоящей силы.",
    "Leo": "В вас — королевское достоинство и щедрое сердце. Вы рождены сиять и согревать других своим теплом.",
    "Vir": "Ваш свет — в мастерстве и внимании к деталям. Вы делаете мир лучше, замечая то, что упускают другие.",
    "Lib": "Ваша сила — в гармонии и партнёрстве. Вы умеете видеть красоту в людях и соединять противоположности.",
    "Sco": "В вас — магнетизм и глубина. Вы не боитесь смотреть в суть вещей и умеете возрождаться из любых перемен.",
    "Sag": "Ваше солнце — это горизонт. Оптимизм, смысл и свобода ведут вас вперёд и заражают других верой.",
    "Cap": "Ваша сила — в характере и терпении. Вы строите свою вершину шаг за шагом, и она обязательно будет взята.",
    "Aqu": "Вы видите будущее раньше других. Свобода, дружба и нестандартные идеи — ваша стихия и ваш дар.",
    "Pis": "Ваш свет — в сострадании и воображении. Вы чувствуете то, что за словами, и умеете исцелять присутствием.",
}
MOON_TEXTS = {
    "Ari": "Эмоции вспыхивают быстро и ярко. Вам важно действовать, чтобы чувствовать себя в безопасности; отходчивость — ваш дар.",
    "Tau": "Душе нужны стабильность, прикосновения и красота. Вы успокаиваетесь через уют, вкусную еду и неспешность.",
    "Gem": "Чувства проходят через слова. Вам важно проговорить переживания и быть услышанной — тогда приходит покой.",
    "Can": "Луна дома: глубочайшая интуиция и привязанность к близким. Вы чувствуете настроение других как своё.",
    "Leo": "Сердцу нужно признание и тепло. Вы щедры в чувствах и расцветаете, когда вас искренне ценят.",
    "Vir": "Спокойствие приходит через порядок и заботу о деталях. Тревожность — обратная сторона вашей чуткости.",
    "Lib": "Душа ищет равновесия и красоты в отношениях. Конфликты выбивают из колеи, гармония — возвращает силы.",
    "Sco": "Чувства глубоки и страстны, вы переживаете всё тотально. Доверие даётся непросто, но оно бесценно.",
    "Sag": "Эмоциям нужен простор и смысл. Оптимизм и путешествия — лучшее лекарство от любой грусти.",
    "Cap": "Вы держите чувства под контролем и опираетесь на себя. Надёжность — ваш язык любви.",
    "Aqu": "Душе нужна свобода и дружеское тепло. Вы переживаете эмоции через идеи и умеете смотреть на них со стороны.",
    "Pis": "Вы впитываете настроения мира как губка. Сострадание, музыка и мечты — ваше естественное состояние.",
}
ASC_TEXTS = {
    "Ari": "Мир видит в вас решительность и энергию. Первое впечатление — смелый человек, который идёт первым.",
    "Tau": "Вы производите впечатление спокойного, надёжного и чувственного человека. От вас веет устойчивостью.",
    "Gem": "Вас воспринимают как лёгкого, остроумного и любопытного собеседника. Молодость души видна сразу.",
    "Can": "Первое впечатление — мягкость и забота. Люди тянутся к вам за теплом и принятием.",
    "Leo": "Вы входите в комнату — и её освещает. Осанка, достоинство и творческая аура заметны всем.",
    "Vir": "Вас видят собранной, умной и внимательной. Скромность и точность — ваша визитная карточка.",
    "Lib": "Вы очаровываете тактом и улыбкой. Люди чувствуют рядом с вами красоту и деликатность.",
    "Sco": "От вас исходит магнетизм и загадка. Взгляд, который видит насквозь, запоминается надолго.",
    "Sag": "Вас воспринимают как открытого, прямого и жизнерадостного человека с широким горизонтом.",
    "Cap": "Вы производите впечатление серьёзного, статусного и надёжного человека. Вам доверяют ответственное.",
    "Aqu": "В вас чувствуют оригинальность и независимость. Дружелюбие с лёгкой дистанцией — ваш стиль.",
    "Pis": "Ваш образ — мечтательный, мягкий, чуть неуловимый. Люди считывают вашу эмпатию без слов.",
}
PLANET_MEANING = {"Mercury": "мышление и общение", "Venus": "любовь, вкус и ценности",
                  "Mars": "энергия, желание и способ действовать", "Jupiter": "рост, удача и мировоззрение",
                  "Saturn": "ответственность, границы и мастерство", "Uranus": "свобода и озарения",
                  "Neptune": "мечта, интуиция и вдохновение", "Pluto": "глубинная трансформация и сила"}
SIGN_STYLE = {"Ari": "смело, быстро и с азартом", "Tau": "спокойно, чувственно и основательно",
              "Gem": "легко, через слово и любопытство", "Can": "мягко, через чувства и заботу",
              "Leo": "ярко, щедро и с достоинством", "Vir": "точно, вдумчиво и с вниманием к деталям",
              "Lib": "деликатно, через гармонию и партнёрство", "Sco": "глубоко, страстно и бескомпромиссно",
              "Sag": "широко, оптимистично и с верой в смысл", "Cap": "дисциплинированно, терпеливо и стратегически",
              "Aqu": "нестандартно, свободно и дружелюбно", "Pis": "интуитивно, образно и сострадательно"}
HOUSE_AREA = {1: "личность и самоподача", 2: "деньги, ресурсы и самооценка", 3: "общение, учёба, ближнее окружение",
              4: "дом, семья, корни", 5: "творчество, радость, дети и романтика", 6: "работа, здоровье, ритуалы",
              7: "партнёрство и брак", 8: "глубокая близость и трансформации", 9: "путешествия, смыслы, образование",
              10: "карьера, статус, призвание", 11: "друзья, сообщества, мечты", 12: "уединение, подсознание, тайное"}


def fmt_pos(p: float) -> str:
    d = int(p)
    m = int(round((p - d) * 60))
    if m == 60:
        d += 1
        m = 0
    return f"{d}°{m:02d}′"


# ---------------- Боковая панель ----------------
st.sidebar.header("📅 Данные рождения")
name = st.sidebar.text_input("Имя", value="Любимая")
bdate = st.sidebar.date_input("Дата рождения", value=datetime(1992, 1, 1),
                              min_value=datetime(1850, 1, 1), max_value=datetime(2149, 12, 31))
btime = st.sidebar.time_input("Время рождения", value=dtime(12, 0), step=60)
st.sidebar.caption("Точное время важно для Асцендента и домов.")

st.sidebar.subheader("📍 Место рождения")
city = st.sidebar.text_input("Город", value="Москва")
nation = st.sidebar.text_input("Страна (2-буквенный код)", value="RU",
                               help="RU, UA, BY, KZ, US, DE, FR, GB, IT, ES…")
mode = st.sidebar.radio("Координаты", ["Найти автоматически", "Ввести вручную"],
                        label_visibility="collapsed")
if mode == "Ввести вручную":
    lat = st.sidebar.number_input("Широта", value=55.7558, format="%.4f")
    lng = st.sidebar.number_input("Долгота", value=37.6173, format="%.4f")
    tz = st.sidebar.text_input("Часовой пояс (IANA)", value="Europe/Moscow",
                               help="Например: Europe/Moscow, Europe/Kiev, Asia/Almaty")

with st.sidebar.expander("⚙️ Система домов"):
    hs_labels = {"P": "Плацидус (стандарт)", "K": "Кох", "W": "Целые знаки",
                 "O": "Порфирий", "R": "Региомонтан", "C": "Кампанус", "A": "Равнодомная"}
    hs = st.selectbox("Система", list(hs_labels), format_func=lambda k: hs_labels[k])

build = st.sidebar.button("✨ Построить карту", type="primary")
st.sidebar.markdown("---")
st.sidebar.caption("Сделано с ❤️ для самой любимой")

# ---------------- Заголовок ----------------
st.title("🌙 Натальная карта")
st.caption("Точный астрономический расчёт · Swiss Ephemeris · профессиональная карта на русском")

# ---------------- Расчёт ----------------
if build:
    with st.spinner("Рассчитываю положения планет…"):
        try:
            kwargs = dict(city=city.strip(), nation=nation.strip().upper(),
                          online=(mode == "Найти автоматически"),
                          active_points=ACTIVE_POINTS, houses_system_identifier=hs)
            if mode == "Ввести вручную":
                kwargs.update(lat=lat, lng=lng, tz_str=tz.strip())
            subject = AstrologicalSubjectFactory.from_birth_data(
                name.strip() or "Любимая", bdate.year, bdate.month, bdate.day,
                btime.hour, btime.minute, **kwargs)
            chart_data = ChartDataFactory.create_natal_chart_data(subject, active_aspects=ACTIVE_ASPECTS)
            drawer = ChartDrawer(chart_data, theme="dark", chart_language="RU",
                                 custom_title=f"Натальная карта · {subject.name}")
            svg = drawer.generate_svg_string(remove_css_variables=True)
            st.session_state["natal"] = {"s": subject, "cd": chart_data, "svg": svg}
        except Exception as e:
            st.session_state.pop("natal", None)
            st.error(f"Не удалось построить карту: {e}")
            st.info("Проверьте название города и код страны (автопоиск требует точного написания). "
                    "Либо переключитесь на «Ввести вручную» и укажите координаты и часовой пояс. "
                    "Если время рождения попадает на перевод часов — сдвиньте его на час.")

# ---------------- Результаты ----------------
if "natal" not in st.session_state:
    st.info("👈 Введите данные слева и нажмите «Построить карту»")
    st.stop()

s = st.session_state["natal"]["s"]
cd = st.session_state["natal"]["cd"]
svg = st.session_state["natal"]["svg"]

sun, moon, asc = s.sun, s.moon, s.ascendant
c1, c2, c3 = st.columns(3)
c1.metric("☉ Солнце", f"{sun.emoji} {SIGNS.get(sun.sign, sun.sign)}")
c2.metric("☽ Луна", f"{moon.emoji} {SIGNS.get(moon.sign, moon.sign)}")
c3.metric("↑ Асцендент", f"{asc.emoji} {SIGNS.get(asc.sign, asc.sign)}")
lp = s.lunar_phase
st.caption(f"📍 {s.city}, {s.nation} · {s.lat:.4f}, {s.lng:.4f} · {s.tz_str} · "
           f"{lp.moon_emoji} {MOON_PHASES_RU.get(lp.moon_phase_name, lp.moon_phase_name)} · "
           f"{'Дневная' if s.is_diurnal else 'Ночная'} карта")

tab1, tab2, tab3, tab4 = st.tabs(["🎡 Карта", "🪐 Планеты и дома", "⚡ Аспекты", "📖 Расшифровка"])

with tab1:
    components.html(f'<div style="background:#0f172a;border-radius:12px">{svg}</div>',
                    height=700, scrolling=True)
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Скачать карту (SVG)", data=svg,
                       file_name=f"natal_{s.name}.svg", mime="image/svg+xml")
    d2.download_button("⬇️ Скачать данные (JSON)",
                       data=s.model_dump_json(indent=2, exclude_none=True),
                       file_name=f"natal_{s.name}.json", mime="application/json")

with tab2:
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Положения точек")
        rows = []
        for pn in ACTIVE_POINTS:
            p = getattr(s, pn.lower(), None)
            if p is None:
                continue
            rows.append({"Точка": PLANETS.get(pn, pn),
                         "Знак": f"{p.emoji} {SIGNS.get(p.sign, p.sign)}",
                         "Позиция": fmt_pos(p.position),
                         "Дом": HOUSE_NUM.get(p.house, "—"),
                         "℞": "℞" if p.retrograde else ""})
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    with right:
        st.subheader("Куспиды домов")
        hrows = []
        for hn in s.houses_names_list:
            h = getattr(s, hn.lower(), None)
            if h is None:
                continue
            hrows.append({"Дом": HOUSE_NUM.get(hn, hn),
                          "Куспид": f"{h.emoji} {SIGNS.get(h.sign, h.sign)} {fmt_pos(h.position)}"})
        st.dataframe(pd.DataFrame(hrows), hide_index=True)

with tab3:
    st.subheader(f"Аспекты ({len(cd.aspects)})")
    arows = []
    for a in sorted(cd.aspects, key=lambda x: x.orbit):
        ru, sym = ASPECTS_RU.get(a.aspect, (a.aspect, ""))
        arows.append({"Планета 1": PLANETS.get(a.p1_name, a.p1_name),
                      "Аспект": f"{sym} {ru}",
                      "Планета 2": PLANETS.get(a.p2_name, a.p2_name),
                      "Орбис": f"{a.orbit:.2f}°"})
    st.dataframe(pd.DataFrame(arows), hide_index=True)
    st.caption("Орбис — отклонение от точного аспекта. Чем он меньше, тем сильнее влияние.")

with tab4:
    st.markdown(f"### ☉ Солнце в {SIGNS.get(sun.sign, sun.sign)} — ядро личности")
    st.write(SUN_TEXTS.get(sun.sign, ""))
    st.markdown(f"### ☽ Луна в {SIGNS.get(moon.sign, moon.sign)} — душа и эмоции")
    st.write(MOON_TEXTS.get(moon.sign, ""))
    st.markdown(f"### ↑ Асцендент в {SIGNS.get(asc.sign, asc.sign)} — как вас видит мир")
    st.write(ASC_TEXTS.get(asc.sign, ""))

    st.markdown("### ⚖️ Баланс стихий")
    for key, label in [("fire", "🔥 Огонь"), ("earth", "🌍 Земля"),
                       ("air", "💨 Воздух"), ("water", "💧 Вода")]:
        pct = int(getattr(cd.element_distribution, f"{key}_percentage", 0))
        st.progress(pct, text=f"{label} — {pct}%")
    st.markdown("### 🧭 Кресты (качества)")
    for key, label in [("cardinal", "Кардинальный — инициатива"),
                       ("fixed", "Фиксированный — устойчивость"),
                       ("mutable", "Мутабельный — гибкость")]:
        pct = int(getattr(cd.quality_distribution, f"{key}_percentage", 0))
        st.progress(pct, text=f"{label} — {pct}%")

    st.markdown("### 🪐 Планеты в знаках и домах")
    for pn in ["Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"]:
        p = getattr(s, pn.lower(), None)
        if p is None:
            continue
        hn = HOUSE_NUM.get(p.house)
        txt = (f"**{PLANETS[pn]} в {SIGNS.get(p.sign, p.sign)}** ({hn or '—'} дом) — "
               f"{PLANET_MEANING[pn]} проявляется {SIGN_STYLE.get(p.sign, '')}. "
               f"Сфера жизни: {HOUSE_AREA.get(hn, '—')}.")
        if p.retrograde:
            txt += " ℞ Ретроградная: энергия направлена внутрь, через переосмысление."
        st.markdown(txt)
    st.caption("Сделано с любовью🪐.")
