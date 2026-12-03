# -*- coding: utf-8 -*-
"""Luna · Натальная карта + ИИ-агент Qwen · Kerykeion v6 (Swiss Ephemeris) + Streamlit"""
import json
import inspect
from datetime import datetime, time as dtime

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Luna · Натальная карта", page_icon="🌙", layout="wide")

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Unbounded:wght@400;600;800&family=Manrope:wght@400;500;700;800&display=swap');
:root{--bg:#070b1f;--surface:#0e1433;--surface2:#141b42;--violet:#8b5cf6;--gold:#f5c04e;--magenta:#ff4d9d;--teal:#35e0c4;--text:#e9e7ff;--muted:#9a94c7;--success:#3ddc97;--warning:#ffb020;--danger:#ff5c7a;--info:#58a6ff;}
html,body,[class*="st-"]{font-family:'Manrope',sans-serif;}
h1,h2,h3{font-family:'Unbounded',sans-serif !important;letter-spacing:.4px;}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stAppViewContainer"]{background:radial-gradient(1100px 750px at 88% -12%,rgba(139,92,246,.30),transparent 60%),radial-gradient(900px 700px at -8% 108%,rgba(255,77,157,.17),transparent 55%),radial-gradient(760px 560px at 55% 45%,rgba(53,224,196,.06),transparent 62%),var(--bg);}
[data-testid="stAppViewContainer"]::before{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;opacity:.55;background-image:radial-gradient(1px 1px at 22% 28%,rgba(255,255,255,.9),transparent 100%),radial-gradient(1px 1px at 68% 12%,rgba(245,192,78,.8),transparent 100%),radial-gradient(1.5px 1.5px at 84% 64%,rgba(255,255,255,.7),transparent 100%),radial-gradient(1px 1px at 40% 78%,rgba(53,224,196,.7),transparent 100%),radial-gradient(1px 1px at 10% 55%,rgba(255,255,255,.6),transparent 100%);background-size:260px 260px,340px 340px,420px 420px,300px 300px,380px 380px;animation:drift 160s linear infinite;}
[data-testid="stAppViewContainer"]::after{content:"";position:fixed;inset:-20%;z-index:0;pointer-events:none;background:radial-gradient(600px 420px at 30% 30%,rgba(139,92,246,.14),transparent 70%),radial-gradient(520px 400px at 72% 68%,rgba(255,77,157,.10),transparent 70%);filter:blur(60px);animation:aurora 26s ease-in-out infinite alternate;}
@keyframes drift{from{background-position:0 0,0 0,0 0,0 0,0 0}to{background-position:260px 520px,-340px 340px,420px -420px,-300px 600px,380px 380px}}
@keyframes aurora{from{transform:translate3d(-2%,-1%,0) rotate(0deg)}to{transform:translate3d(2%,2%,0) rotate(3deg)}}
section.main{position:relative;z-index:1;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,rgba(10,14,38,.96),rgba(14,20,51,.96));border-right:1px solid rgba(139,92,246,.28);}
[data-testid="stSidebar"] h3{color:var(--gold);font-size:.95rem;}
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-track{background:#0a0f28}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,var(--violet),var(--magenta));border-radius:8px;border:2px solid #0a0f28}
::-webkit-scrollbar-thumb:hover{background:linear-gradient(180deg,var(--gold),var(--magenta))}
*{scrollbar-width:thin;scrollbar-color:#8b5cf6 #0a0f28;}
.hero-title{font-family:'Unbounded',sans-serif;font-weight:800;font-size:clamp(1.9rem,4vw,3rem);line-height:1.1;background:linear-gradient(92deg,var(--gold) 0%,var(--magenta) 48%,var(--violet) 85%);-webkit-background-clip:text;background-clip:text;color:transparent;margin:.2rem 0 .4rem;}
.hero-sub{color:var(--muted);font-size:.95rem;margin-bottom:.8rem;}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin:.4rem 0 1rem;}
.pill{display:inline-flex;align-items:center;gap:6px;padding:5px 12px;border-radius:999px;font-size:.78rem;font-weight:700;border:1px solid;}
.pill.ok{color:var(--success);border-color:rgba(61,220,151,.45);background:rgba(61,220,151,.08);}
.pill.warn{color:var(--warning);border-color:rgba(255,176,32,.45);background:rgba(255,176,32,.08);}
.pill.info{color:var(--info);border-color:rgba(88,166,255,.45);background:rgba(88,166,255,.08);}
.cap-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:12px;margin:.4rem 0 1.2rem;}
.cap{background:linear-gradient(160deg,rgba(20,27,66,.88),rgba(14,20,51,.62));border:1px solid rgba(139,92,246,.28);border-radius:16px;padding:13px 15px;animation:fadeUp .6s ease both;transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease;}
.cap:hover{transform:translateY(-3px);border-color:rgba(245,192,78,.6);box-shadow:0 10px 30px rgba(139,92,246,.22);}
.cap:nth-child(2){animation-delay:.06s}.cap:nth-child(3){animation-delay:.12s}.cap:nth-child(4){animation-delay:.18s}.cap:nth-child(5){animation-delay:.24s}.cap:nth-child(6){animation-delay:.3s}.cap:nth-child(7){animation-delay:.36s}.cap:nth-child(8){animation-delay:.42s}
.cap .ic{font-size:1.25rem}.cap b{display:block;color:var(--gold);font-size:.86rem;margin:.3rem 0 .2rem;}
.cap span{color:var(--muted);font-size:.78rem;line-height:1.35;display:block;}
@keyframes fadeUp{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
[data-testid="stTabs"]{animation:fadeUp .5s ease both;}
[data-baseweb="tab-list"]{gap:6px;background:rgba(14,20,51,.65);border:1px solid rgba(139,92,246,.25);border-radius:14px;padding:6px;flex-wrap:wrap;}
[data-baseweb="tab"]{border-radius:10px;color:var(--muted);font-weight:700;height:auto;padding:8px 14px;}
[aria-selected="true"]{background:linear-gradient(135deg,rgba(139,92,246,.4),rgba(255,77,157,.28)) !important;color:#fff !important;}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none;}
[data-testid="stMetric"]{background:linear-gradient(160deg,rgba(139,92,246,.16),rgba(20,27,66,.72));border:1px solid rgba(139,92,246,.35);border-radius:16px;padding:14px 16px;box-shadow:0 8px 30px rgba(0,0,0,.35);animation:fadeUp .5s ease both;}
[data-testid="stMetricValue"]{color:var(--gold);font-family:'Unbounded',sans-serif;font-size:1.25rem;}
[data-testid="stMetricLabel"]{color:var(--muted);}
.stButton>button{background:linear-gradient(135deg,var(--violet),var(--magenta));color:#fff;border:none;border-radius:12px;font-weight:800;transition:transform .15s ease,box-shadow .15s ease,filter .15s ease;}
.stButton>button:hover{transform:translateY(-1px);box-shadow:0 8px 26px rgba(139,92,246,.45);filter:brightness(1.08);color:#fff;}
.stButton>button:active{transform:translateY(0);}
.stButton>button:disabled{background:#2a2f55;color:#7a7fa8;box-shadow:none;transform:none;}
.stDownloadButton>button{background:transparent;border:1px solid rgba(245,192,78,.6);color:var(--gold);border-radius:12px;font-weight:700;}
.stDownloadButton>button:hover{background:rgba(245,192,78,.12);border-color:var(--gold);color:var(--gold);}
[data-testid="stSidebar"] .stButton>button{width:100%;}
[data-baseweb="input"],[data-baseweb="select"]>div{background:var(--surface) !important;border-color:rgba(139,92,246,.35) !important;border-radius:10px !important;}
[data-baseweb="input"]:focus-within,[data-baseweb="select"]>div:focus-within{border-color:var(--gold) !important;box-shadow:0 0 0 2px rgba(245,192,78,.2);}
[data-testid="stChatMessage"]{background:rgba(14,20,51,.68);border:1px solid rgba(139,92,246,.25);border-radius:16px;padding:.6rem .9rem;animation:fadeUp .35s ease both;}
[data-testid="stChatInput"]{border-color:rgba(139,92,246,.4);}
[data-testid="stSlider"] [role="slider"]{background:var(--gold);border-color:var(--gold);}
[data-testid="stToggle"] input:checked+div{background:var(--violet) !important;}
.bar-row{display:flex;align-items:center;gap:10px;margin:.35rem 0;}
.bar-label{min-width:190px;color:var(--text);font-size:.85rem;font-weight:700;}
.bar-track{flex:1;height:12px;border-radius:8px;background:rgba(139,92,246,.14);overflow:hidden;border:1px solid rgba(139,92,246,.2);}
.bar-fill{height:100%;border-radius:8px;animation:grow 1s ease both;}
.bar-val{min-width:44px;text-align:right;color:var(--muted);font-size:.82rem;font-weight:700;}
@keyframes grow{from{width:0}}
.note-card{background:linear-gradient(160deg,rgba(20,27,66,.9),rgba(14,20,51,.65));border:1px solid rgba(139,92,246,.3);border-radius:16px;padding:16px 18px;margin:.4rem 0 1rem;}
.note-card h4{margin:.1rem 0 .5rem;color:var(--gold);font-family:'Unbounded',sans-serif;font-size:.95rem;}
.note-card p,.note-card li{color:var(--muted);font-size:.86rem;line-height:1.5;}
@media (prefers-reduced-motion:reduce){*{animation:none !important;transition:none !important;}}
@media (max-width:640px){.bar-label{min-width:120px;font-size:.75rem;}.cap-grid{grid-template-columns:repeat(auto-fit,minmax(150px,1fr));}}
"""
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

# LOGIC:START
from kerykeion import AstrologicalSubjectFactory, ChartDataFactory, ChartDrawer

BASE_POINTS = ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn",
               "Uranus", "Neptune", "Pluto", "Ascendant", "Medium_Coeli",
               "Descendant", "Imum_Coeli"]
BASE_ASPECTS = [("conjunction", 10), ("opposition", 10), ("trine", 8),
                ("sextile", 6), ("square", 5), ("quintile", 1)]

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
HOUSE_LABELS = {"P": "Плацидус (стандарт)", "K": "Кох", "W": "Целые знаки",
                "O": "Порфирий", "R": "Региомонтан", "C": "Кампанус", "A": "Равнодомная"}
THEME_LABELS = {"dark": "Тёмная", "classic": "Классическая", "black-and-white": "Чёрно-белая"}
STYLE_LABELS = {"modern": "Современный", "classic": "Классический"}
LANG_LABELS = {"RU": "Русский", "EN": "English"}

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

SYS_BASE = (
    "Ты — Кери, тёплый и мудрый астролог-консультант. Отвечай по-русски, обращайся к человеку по имени и на «ты». "
    "Опирайся только на данные карты ниже: называй реальные положения (знак, дом, аспекты), ничего не выдумывай. "
    "Тон поддерживающий, без фатализма и запугивания. Никаких медицинских, финансовых или юридических предписаний. "
    "Астрология — символическая развлекательная практика; мягко напоминай об этом, если речь о серьёзных решениях. "
    "Используй markdown: короткие абзацы, списки, эмодзи умеренно. Если данных не хватает — скажи честно.\n\n"
)
QUICK_PROMPTS = [
    ("🌟 Полный портрет", "Составь тёплый цельный портрет личности по этой карте: характер, дары, внутренние противоречия и как их примирить."),
    ("💖 Любовь", "Что карта говорит о любви и отношениях: Венера, Луна, 7 дом? Как мне лучше любить и быть любимой?"),
    ("💼 Призвание", "Проанализируй призвание и карьеру: MC, 10 дом, Сатурн, Солнце. Где моя реализация?"),
    ("🌙 Эмоции", "Расскажи о моём эмоциональном мире по Луне: что даёт чувство опоры и как справляться с тревогой?"),
    ("💪 Сильные стороны", "Назови 5 моих сильных сторон по карте и как опираться на них каждый день."),
    ("🧭 Совет дня", "Дай один мягкий совет на сегодня, опираясь на карту. Без прогнозов и фатализма."),
]


def fmt_pos(p: float) -> str:
    d = int(p)
    m = int(round((p - d) * 60))
    if m == 60:
        d += 1
        m = 0
    return f"{d}°{m:02d}′"


def build_points(settings: dict) -> list:
    pts = list(BASE_POINTS)
    if settings["nodes"]:
        pts += ["Mean_North_Lunar_Node", "True_North_Lunar_Node",
                "Mean_South_Lunar_Node", "True_South_Lunar_Node"]
    if settings["chiron"]:
        pts.append("Chiron")
    if settings["lilith"]:
        pts.append("Mean_Lilith")
    return pts


def scaled_aspects(orb_pct: int) -> list:
    return [{"name": n, "orb": max(0.5, round(o * orb_pct / 100.0, 1))} for n, o in BASE_ASPECTS]


def _render(s, settings: dict) -> dict:
    cd = ChartDataFactory.create_natal_chart_data(s, active_aspects=scaled_aspects(settings["orb"]))
    kw = dict(theme=settings["theme"], chart_language=settings["lang"],
              custom_title=f"Натальная карта · {s.name}")
    if "style" in inspect.signature(ChartDrawer.__init__).parameters:
        kw["style"] = settings["style"]
    svg = ChartDrawer(cd, **kw).generate_svg_string(remove_css_variables=True)
    return {"s": s, "cd": cd, "svg": svg}


def compute_chart(birth: dict, settings: dict) -> dict:
    s = AstrologicalSubjectFactory.from_birth_data(
        birth["name"], birth["y"], birth["m"], birth["d"], birth["hh"], birth["mm"],
        city=birth["city"], nation=birth["nation"],
        lng=birth["lng"], lat=birth["lat"], tz_str=birth["tz"],
        online=False, active_points=build_points(settings),
        houses_system_identifier=settings["hs"])
    return _render(s, settings)


def compute_online(name, y, m, d, hh, mm, city, nation, settings: dict) -> dict:
    s = AstrologicalSubjectFactory.from_birth_data(
        name, y, m, d, hh, mm, city=city, nation=nation, online=True,
        active_points=build_points(settings), houses_system_identifier=settings["hs"])
    return _render(s, settings)


def birth_from_subject(s) -> dict:
    return {"name": s.name, "y": s.year, "m": s.month, "d": s.day,
            "hh": s.hour, "mm": s.minute, "city": s.city, "nation": s.nation,
            "lat": s.lat, "lng": s.lng, "tz": s.tz_str}


def birth_sig(b: dict) -> str:
    return f"{b['name']}|{b['y']}-{b['m']}-{b['d']}|{b['hh']}:{b['mm']}|{b['city']}|{b['nation']}"


def chart_context(s, cd) -> str:
    lines = [f"Имя: {s.name}",
             f"Рождение: {s.day:02d}.{s.month:02d}.{s.y if hasattr(s, 'y') else s.year} "
             f"{s.hour:02d}:{s.minute:02d}, {s.city} ({s.nation}), часовой пояс {s.tz_str}",
             f"Карта: {'дневная' if s.is_diurnal else 'ночная'}, "
             f"Луна при рождении: {MOON_PHASES_RU.get(s.lunar_phase.moon_phase_name, s.lunar_phase.moon_phase_name)}"]
    for pn in s.active_points:
        p = getattr(s, pn.lower(), None)
        if p is None:
            continue
        retro = " ℞" if p.retrograde else ""
        lines.append(f"{PLANETS.get(pn, pn)}: {SIGNS.get(p.sign, p.sign)} {fmt_pos(p.position)}, "
                     f"дом {HOUSE_NUM.get(p.house, '—')}{retro}")
    houses = []
    for hn in s.houses_names_list:
        h = getattr(s, hn.lower(), None)
        if h is not None:
            houses.append(f"{HOUSE_NUM.get(hn)} дом {SIGNS.get(h.sign, h.sign)} {fmt_pos(h.position)}")
    lines.append("Куспиды домов: " + "; ".join(houses))
    ed, qd = cd.element_distribution, cd.quality_distribution
    lines.append(f"Стихии: огонь {getattr(ed, 'fire_percentage', 0)}%, земля {getattr(ed, 'earth_percentage', 0)}%, "
                 f"воздух {getattr(ed, 'air_percentage', 0)}%, вода {getattr(ed, 'water_percentage', 0)}%")
    lines.append(f"Кресты: кардинальный {getattr(qd, 'cardinal_percentage', 0)}%, "
                 f"фиксированный {getattr(qd, 'fixed_percentage', 0)}%, мутабельный {getattr(qd, 'mutable_percentage', 0)}%")
    top = sorted(cd.aspects, key=lambda a: a.orbit)[:18]
    asp = [f"{PLANETS.get(a.p1_name, a.p1_name)} {ASPECTS_RU.get(a.aspect, (a.aspect, ''))[0]} "
           f"{PLANETS.get(a.p2_name, a.p2_name)} (орбис {a.orbit:.1f}°)" for a in top]
    lines.append("Главные аспекты: " + "; ".join(asp))
    return "\n".join(lines)


def agent_system(s, cd, include: bool) -> str:
    if include:
        return SYS_BASE + "ДАННЫЕ КАРТЫ:\n" + chart_context(s, cd)
    return SYS_BASE + "Карта не передана: отвечай общими принципами астрологии и мягко уточняй данные."


def stream_agent(key, base, model, system, history, max_tokens=1200):
    from openai import OpenAI
    client = OpenAI(api_key=key, base_url=base, timeout=60)
    stream = client.chat.completions.create(
        model=model, messages=[{"role": "system", "content": system}] + history[-12:],
        stream=True, temperature=0.7, max_tokens=max_tokens)
    for ch in stream:
        if ch.choices:
            delta = ch.choices[0].delta
            if delta and delta.content:
                yield delta.content


def ping_agent(key, base, model) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=key, base_url=base, timeout=30)
    r = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": "Ответь одним словом: связь"}],
        max_tokens=8, temperature=0)
    return (r.choices[0].message.content or "").strip()


def local_portrait(s, cd) -> str:
    sun, moon, asc = s.sun, s.moon, s.ascendant
    md = [f"# 🌙 Портрет · {s.name}",
          f"*{s.day:02d}.{s.month:02d}.{s.year} {s.hour:02d}:{s.minute:02d} · {s.city} ({s.nation})*", "",
          f"## ☉ Солнце в {SIGNS.get(sun.sign, sun.sign)} — ядро личности", SUN_TEXTS.get(sun.sign, ""), "",
          f"## ☽ Луна в {SIGNS.get(moon.sign, moon.sign)} — душа и эмоции", MOON_TEXTS.get(moon.sign, ""), "",
          f"## ↑ Асцендент в {SIGNS.get(asc.sign, asc.sign)} — как вас видит мир", ASC_TEXTS.get(asc.sign, ""), "",
          "## 🪐 Планеты в знаках и домах"]
    for pn in ["Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"]:
        p = getattr(s, pn.lower(), None)
        if p is None:
            continue
        hn = HOUSE_NUM.get(p.house)
        line = (f"- **{PLANETS[pn]} в {SIGNS.get(p.sign, p.sign)}** ({hn or '—'} дом) — "
                f"{PLANET_MEANING[pn]} проявляется {SIGN_STYLE.get(p.sign, '')}. "
                f"Сфера жизни: {HOUSE_AREA.get(hn, '—')}.")
        if p.retrograde:
            line += " ℞ Ретроградная: энергия направлена внутрь, через переосмысление."
        md.append(line)
    md += ["", "## ⚡ Ключевые аспекты"]
    for a in sorted(cd.aspects, key=lambda x: x.orbit)[:5]:
        ru, sym = ASPECTS_RU.get(a.aspect, (a.aspect, ""))
        md.append(f"- {sym} {PLANETS.get(a.p1_name, a.p1_name)} {ru} {PLANETS.get(a.p2_name, a.p2_name)} "
                  f"(орбис {a.orbit:.2f}°)")
    md += ["", "*Эй Кабачок !*"]
    return "\n".join(md)


def bars_html(items) -> str:
    rows = "".join(
        f'<div class="bar-row"><div class="bar-label">{lab}</div>'
        f'<div class="bar-track"><div class="bar-fill" style="width:{max(0, min(100, int(pct)))}%;'
        f'background:{col};box-shadow:0 0 12px {col}66"></div></div>'
        f'<div class="bar-val">{int(pct)}%</div></div>'
        for lab, pct, col in items)
    return f"<div>{rows}</div>"


def get_secret(name: str) -> str:
    try:
        return str(st.secrets.get(name, "") or "")
    except Exception:
        return ""
# LOGIC:END

SVG_HEAD = """<style>
html,body{margin:0;padding:0;background:#0f172a;}
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-track{background:#0a0f28}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,#8b5cf6,#ff4d9d);border-radius:8px;border:2px solid #0a0f28}
::-webkit-scrollbar-thumb:hover{background:linear-gradient(180deg,#f5c04e,#ff4d9d)}
.wrap{background:#0f172a;border-radius:12px;padding:6px;}
</style><div class="wrap">"""
