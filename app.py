import streamlit as st
import json

# 1. Oldal beállításai
st.set_page_config(
    page_title="Monet – Privát Tudástár & App Indítópult",
    page_icon="🎨",
    layout="wide"
)

# 2. Jelszavas védelem (Secrets használatával)
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    col_login1, col_login2, col_login3 = st.columns([1, 2, 1])
    with col_login2:
        st.title("🔒 Monet – Privát Belépés")
        st.markdown("*30 Év Kérdései – Személyes Interaktív Tudástár*")
        st.divider()
        pwd = st.text_input("Add meg a jelszót a belépéshez:", type="password")
        if st.button("Belépés", type="primary", use_container_width=True):
            # Ellenőrzés a Streamlit Secrets-ből
            if "APP_PASSWORD" in st.secrets and pwd == st.secrets["APP_PASSWORD"]:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("❌ Hibás jelszó! (Ellenőrizd a Streamlit Secrets beállítást is.)")
    st.stop()

# --- INNENTŐL CSAK BEJELENTKEZÉS UTÁN LÁTHATÓ ---

# Adatok betöltése
@st.cache_data
def load_apps():
    with open("apps.json", "r", encoding="utf-8") as f:
        return json.load(f)

try:
    data = load_apps()
except FileNotFoundError:
    st.error("⚠️ Hiányzik az 'apps.json' fájl! Hozd létre ugyanabban a mappában.")
    st.stop()

apps = data.get("apps", [])

# Fejléc és Statisztika sáv
st.title(f"🎨 {data.get('portfolioTitle', 'Monet – App Indítópult')}")
st.markdown(f"*{data.get('subtitle', '')}*")

col_stat1, col_stat2, col_stat3 = st.columns(3)
with col_stat1:
    st.metric("Összes applikáció", f"{len(apps)} db")
with col_stat2:
    unique_cats = len(set(a["category"] for a in apps))
    st.metric("Témakörök száma", f"{unique_cats} kategória")
with col_stat3:
    ready_count = len([a for a in apps if a.get("status") == "Kész"])
    st.metric("Publikált / Kész", f"{ready_count} db")

st.divider()

# Oldalsáv: Keresés, Szűrők és Kijelentkezés
st.sidebar.header("🔍 Keresés & Szűrés")
search_query = st.sidebar.text_input("Keresés név, leírás vagy címke alapján:", placeholder="pl. hormonok, pénz, kvíz...")

categories = ["Összes kategória"] + sorted(list(set(a["category"] for a in apps)))
selected_cat = st.sidebar.selectbox("Kategória:", categories)

all_tags = sorted(list(set(tag for a in apps for tag in a.get("tags", []))))
selected_tag = st.sidebar.selectbox("Címke (Tag):", ["Összes címke"] + all_tags)

cols_per_row = st.sidebar.slider("Kártyák száma soronként:", min_value=1, max_value=3, value=2)

st.sidebar.divider()
if st.sidebar.button("🚪 Kijelentkezés", use_container_width=True):
    st.session_state.authenticated = False
    st.rerun()

# Szűrési logika
filtered_apps = apps

if selected_cat != "Összes kategória":
    filtered_apps = [a for a in filtered_apps if a["category"] == selected_cat]

if selected_tag != "Összes címke":
    filtered_apps = [a for a in filtered_apps if selected_tag in a.get("tags", [])]

if search_query:
    q = search_query.lower()
    filtered_apps = [
        a for a in filtered_apps
        if q in a["title"].lower()
        or q in a["description"].lower()
        or any(q in t.lower() for t in a.get("tags", []))
    ]

# Találatok megjelenítése rácsos (kártyás) elrendezésben
st.subheader(f"Megjelenített alkalmazások ({len(filtered_apps)} db)")

if not filtered_apps:
    st.info("Nincs a keresési feltételeknek megfelelő alkalmazás.")
else:
    for i in range(0, len(filtered_apps), cols_per_row):
        cols = st.columns(cols_per_row)
        for j in range(cols_per_row):
            if i + j < len(filtered_apps):
                app_item = filtered_apps[i + j]
                with cols[j]:
                    with st.container(border=True):
                        st.markdown(f"### {app_item.get('icon', '📱')} {app_item['title']}")
                        st.caption(f"📂 **{app_item['category']}** | Állapot: `{app_item.get('status', 'Kész')}`")
                        st.write(app_item["description"])
                        
                        # Címkék megjelenítése
                        tags_str = " ".join([f"`#{t}`" for t in app_item.get("tags", [])])
                        st.markdown(tags_str)
                        
                        st.write("")
                        st.link_button(
                            "🚀 Alkalmazás megnyitása",
                            url=app_item["url"],
                            use_container_width=True,
                            type="primary"
                        )
