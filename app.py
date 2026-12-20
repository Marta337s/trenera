"""
TrenerAI — prototyp poziomy aplikacji do edukacji, analizy i motywacji
w zakresie podstawowych ćwiczeń sportowych.

Uruchomienie:  streamlit run app.py
"""

import streamlit as st

import data
import analyzer

import database as db
from exercise_library import render_library
from reminder import render_reminder
from fms_module import render_fms_analysis, render_fms_history
import motivation as motivation_tips
import hashlib
from pathlib import Path

db.init_db()

# === KONFIGURACJA STRONY ===
st.set_page_config(
    page_title="TrenerAI — analiza ćwiczeń sportowych",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded",
)


# === ZARZĄDZANIE STANEM APLIKACJI ===

def go_home():
    """Powrót na stronę główną."""
    st.session_state.page = "home"


def go_to(page: str):
    """Przejście do wybranego modułu."""
    st.session_state.page = page


if "page" not in st.session_state:
    st.session_state.page = "home"

if "selected_exercise" not in st.session_state:
    st.session_state.selected_exercise = None

if "user" not in st.session_state:
    st.session_state.user = None

if "last_saved_file" not in st.session_state:
    st.session_state.last_saved_file = None


# === NAGŁÓWEK APLIKACJI ===

def render_header():
    col_logo, col_home = st.columns([6, 1])
    with col_logo:
        st.markdown("## 🏋️ TrenerAI")
    with col_home:
        st.button("🏠 Start", on_click=go_home, use_container_width=True)


# === STRONA GŁÓWNA ===

def render_home():
    st.markdown(
        """
        Witaj w **TrenerAI** — aplikacji, która pomoże Ci ćwiczyć **poprawnie, świadomie i z motywacją**.
        Wybierz jeden z trzech modułów:
        """
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div style='text-align:center; padding:1.2rem; border-radius:12px;
                        background:linear-gradient(135deg,#e3f2fd,#bbdefb); min-height:220px;'>
                <div style='font-size:3rem;'>📚</div>
                <h3 style='margin:0.4rem 0;'>Edukacja</h3>
                <p style='font-size:0.9rem; color:#37474f;'>
                    Prawidłowa technika ćwiczeń, typowe błędy
                    oraz pozycje literaturowe.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button("Przejdź do edukacji", key="btn_edu", use_container_width=True,
                  on_click=go_to, args=("education",))

    with col2:
        st.markdown(
            """
            <div style='text-align:center; padding:1.2rem; border-radius:12px;
                        background:linear-gradient(135deg,#fff3e0,#ffe0b2); min-height:220px;'>
                <div style='font-size:3rem;'>📹</div>
                <h3 style='margin:0.4rem 0;'>Analiza</h3>
                <p style='font-size:0.9rem; color:#37474f;'>
                    Wgraj nagranie wideo — ocenimy poprawność
                    techniki i podpowiemy, co poprawić.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button("Przejdź do analizy", key="btn_ana", use_container_width=True,
                  on_click=go_to, args=("analysis",))

    with col3:
        st.markdown(
            """
            <div style='text-align:center; padding:1.2rem; border-radius:12px;
                        background:linear-gradient(135deg,#e8f5e9,#c8e6c9); min-height:220px;'>
                <div style='font-size:3rem;'>🔥</div>
                <h3 style='margin:0.4rem 0;'>Motywacja</h3>
                <p style='font-size:0.9rem; color:#37474f;'>
                    Profile znanych sportowców, artykuły
                    „dlaczego warto" oraz plan treningowy.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button("Przejdź do motywacji", key="btn_mot", use_container_width=True,
                  on_click=go_to, args=("motivation",))

    st.divider()

    st.button("Biblioteka ćwiczeń", key="btn_library", on_click=go_to, args=("library",))
    st.button("Przypomnienia", key="btn_reminder", on_click=go_to, args=("reminder",))
    st.button("Historia analiz FMS", key="btn_fms_history", on_click=go_to, args=("fms_history",))
    st.markdown("### 🏃 Ćwiczenia dostępne w dotychczasowym prototypie")
    cols = st.columns(len(data.EXERCISES))
    for col, (key, ex) in zip(cols, data.EXERCISES.items()):
        with col:
            st.markdown(
                f"""
                <div style='text-align:center; padding:0.8rem; border-radius:10px;
                            border:1px solid #e0e0e0; background:#fafafa;'>
                    <div style='font-size:2rem;'>{ex['icon']}</div>
                    <b>{ex['name']}</b><br>
                    <span style='font-size:0.8rem; color:#616161;'>{ex['category']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


# === MODUŁ 1: EDUKACJA ===

def render_education():
    st.header("📚 Moduł edukacyjny")
    st.markdown("Wybierz ćwiczenie, aby poznać prawidłową technikę, typowe błędy i literaturę.")

    # Wybór ćwiczenia
    selected = st.selectbox(
        "Ćwiczenie:",
        options=list(data.EXERCISES.keys()),
        format_func=lambda k: f"{data.EXERCISES[k]['icon']} {data.EXERCISES[k]['name']}",
        index=0,
    )
    ex = data.EXERCISES[selected]

    col_info, col_tech = st.columns([1, 2])

    with col_info:
        st.markdown(f"### {ex['icon']} {ex['name']} ({ex['name_en']})")
        st.markdown(f"**Kategoria:** {ex['category']}")
        st.markdown(f"**Poziom:** {ex['difficulty']}")
        st.markdown(ex["description"])

        st.markdown("#### 💪 Zaangażowane mięśnie")
        for m in ex["muscles"]:
            st.markdown(f"- {m}")

    with col_tech:
        st.markdown("#### ✅ Prawidłowa technika krok po kroku")
        for i, step in enumerate(ex["technique_steps"], 1):
            st.markdown(f"**{i}.** {step}")

        st.markdown("#### ⚠️ Typowe błędy i jak ich unikać")
        for mistake, fix in ex["common_mistakes"]:
            with st.expander(f"❌ {mistake}"):
                st.markdown(f"**💡 Rozwiązanie:** {fix}")

        st.markdown("#### 📖 Pozycje literaturowe")
        for ref in ex["literature"]:
            doi_link = (
                f" — [DOI](https://doi.org/{ref['doi']})"
                if ref.get("doi") else ""
            )
            st.markdown(
                f"- **{ref['authors']}** ({ref['year']}). "
                f"*{ref['title']}*. {ref['journal']}, {ref['volume']}, "
                f"{ref['pages']}.{doi_link}"
            )

        st.markdown("#### 💡 Praktyczne wskazówki")
        for tip in ex["tips"]:
            st.markdown(f"- {tip}")

    st.divider()
    col_back, col_next = st.columns(2)
    with col_back:
        st.button("⬅️ Strona główna", on_click=go_home, use_container_width=True)
    with col_next:
        st.button(
            "📹 Przejdź do analizy tego ćwiczenia ➡️",
            on_click=go_to,
            args=("analysis",),
            use_container_width=True,
        )


# === MODUŁ 2: ANALIZA ===

def render_analysis():
    render_fms_analysis(st.session_state.user)


# === MODUŁ 3: MOTYWACJA ===

def render_motivation():
    st.header("🔥 Moduł motywacyjny")
    st.markdown("Znajdź inspirację, poznaj korzyści i ułóż plan treningowy.")

    tabs = st.tabs(["🌟 Inspiracje i profile", "📖 Dlaczego warto?", "🗓️ Plan treningowy"])

    # --- Zakładka 1: profile social media ---
    with tabs[0]:
        selected = st.selectbox(
            "Wybierz ćwiczenie, które Cię interesuje:",
            options=list(data.MOTIVATION.keys()),
            format_func=lambda k: f"{data.EXERCISES[k]['icon']} {data.EXERCISES[k]['name']}",
            key="mot_exercise",
        )
        mot = data.MOTIVATION[selected]

        st.markdown(f"> 💬 *{mot['quote']}*")

        st.markdown("#### 📱 Polecani twórcy i profile w social mediach")
        cols = st.columns(len(mot["social_profiles"]))
        for col, profile in zip(cols, mot["social_profiles"]):
            with col:
                st.markdown(
                    f"""
                    <div style='padding:0.9rem; border-radius:10px; border:1px solid #e0e0e0;
                                background:#fafafa; text-align:center;'>
                        <div style='font-size:0.85rem; color:#616161;'>{profile['platform']}</div>
                        <b>{profile['name']}</b><br>
                        <span style='font-size:0.8rem; color:#1565c0;'>{profile['handle']}</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.link_button("🔗 Odwiedź profil", profile["url"], use_container_width=True)

        st.markdown("#### 📰 Artykuły motywacyjne — „dlaczego warto?”")
        for article in mot["articles"]:
            st.markdown(
                f"- [{article['title']}]({article['url']}) — *{article['source']}*"
            )

    # --- Zakładka 2: dlaczego warto ---
    with tabs[1]:
        selected2 = st.selectbox(
            "Ćwiczenie:",
            options=list(data.EXERCISES.keys()),
            format_func=lambda k: f"{data.EXERCISES[k]['icon']} {data.EXERCISES[k]['name']}",
            key="why_exercise",
        )
        ex = data.EXERCISES[selected2]

        st.markdown(f"### Dlaczego warto wykonywać: {ex['icon']} {ex['name']}?")
        st.markdown(ex["description"])
        st.markdown("#### ✅ Korzyści z regularnego wykonywania")
        for m in ex["muscles"]:
            st.markdown(f"- wzmacnia: **{m}**")
        for tip in ex["tips"]:
            st.markdown(f"- 💡 {tip}")

        st.markdown("#### 📖 Piśmiennictwo naukowe (dla dociekliwych)")
        for ref in ex["literature"]:
            st.markdown(
                f"- {ref['authors']} ({ref['year']}). *{ref['title']}*. "
                f"{ref['journal']}, {ref['volume']}."
            )

    # --- Zakładka 3: plan treningowy ---
    with tabs[2]:
        plan_name = st.selectbox(
            "Wybierz plan dopasowany do Twojego poziomu:",
            options=list(data.TRAINING_PLANS.keys()),
        )
        plan = data.TRAINING_PLANS[plan_name]

        st.markdown(f"**{plan_name}**")
        st.markdown(plan["description"])

        for day in plan["days"]:
            with st.expander(f"📅 {day['day']}"):
                df_data = [
                    {
                        "Ćwiczenie": e["name"],
                        "Serie": e["sets"],
                        "Powtórzenia": e["reps"],
                        "Przerwa": e["rest"],
                    }
                    for e in day["exercises"]
                ]
                import pandas as pd
                st.dataframe(pd.DataFrame(df_data), use_container_width=True, hide_index=True)

        st.info("💡 **Pamiętaj:** każdy plan zacznij od rozgrzewki (5–10 min) i zakończ schłodzeniem. "
                "Słuchaj swojego ciała — ból (nie mylić ze zmęczeniem) to sygnał do przerwy.")

    st.divider()
    st.subheader("💡 Dodatkowe wskazówki motywacyjne")
    motivation_tips.render_motivation(go_home)
    st.divider()
    st.button("⬅️ Strona główna", on_click=go_home)

# === REJESTRACJA I LOGOWANIE ===
def render_profile():
    st.header("📊 Twoje przesłane materiały i oceny")
    if st.session_state.user is None:
        st.warning("Zaloguj się, aby zobaczyć swoje wyniki.")
        return

    videos = db.get_user_videos(st.session_state.user["id"])
    if videos:
        import pandas as pd
        df = pd.DataFrame(videos, columns=["Ćwiczenie", "Plik", "Ocena", "Powtórzenia", "Data"])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Brak zapisanych filmów.")
    st.button("⬅️ Strona główna", on_click=go_home)


def render_auth_sidebar():
    st.subheader("👤 Konto")
    if st.session_state.user is None:
        tab_login, tab_register = st.tabs(["Logowanie", "Rejestracja"])
        with tab_login:
            with st.form("login_form", clear_on_submit=True):
                email = st.text_input("E-mail")
                password = st.text_input("Hasło", type="password")
                if st.form_submit_button("Zaloguj", use_container_width=True):
                    user = db.login_user(email, password)
                    if user:
                        st.session_state.user = {"id": user[0], "email": user[1]}
                        st.rerun()
                    else:
                        st.error("Błędny e-mail lub hasło.")
        with tab_register:
            with st.form("register_form", clear_on_submit=True):
                email = st.text_input("E-mail")
                password = st.text_input("Hasło", type="password")
                if st.form_submit_button("Zarejestruj", use_container_width=True):
                    if email and password and db.register_user(email, password):
                        st.success("Konto utworzone! Zaloguj się.")
                    else:
                        st.error("Błąd rejestracji lub e-mail zajęty.")
    else:
        st.success(f"Zalogowano: **{st.session_state.user['email']}** (ID: {st.session_state.user['id']})")
        if st.button("📊 Moje wyniki", use_container_width=True):
            go_to("profile")
            st.rerun()
        if st.button("🚪 Wyloguj", use_container_width=True):
            st.session_state.user = None
            st.session_state.last_saved_file = None
            st.session_state.pop("analysis_cache_key", None)
            st.session_state.pop("analysis_cache", None)
            st.session_state.page = "home"
            st.rerun()


# === GŁÓWNA LOGIKA NAWIGACJI ===

def main():
    with st.sidebar:
        st.markdown("## 🏋️ TrenerAI")
        st.caption("Edukacja · Analiza · Motywacja")
        st.divider()

        st.button("Biblioteka ćwiczeń", key="sidebar_library", on_click=go_to, args=("library",))
        st.button("Analiza", key="sidebar_analysis", on_click=go_to, args=("analysis",))
        st.button("Przypomnienia", key="sidebar_reminder", on_click=go_to, args=("reminder",))
        st.button("Historia analiz", key="sidebar_fms_history", on_click=go_to, args=("fms_history",))
        render_auth_sidebar()

        st.divider()
        st.caption(
            "Prototyp poziomy v2 · Streamlit + MediaPipe Pose\n\n"
            "Aplikacja ma charakter edukacyjny i nie zastępuje "
            "konsultacji z trenerem lub fizjoterapeutą."
        )

    render_header()

    page = st.session_state.page
    if page == "home":
        render_home()
    elif page == "library":
        render_library()
    elif page == "education":
        render_education()
    elif page == "analysis":
        render_analysis()
    elif page == "motivation":
        render_motivation()
    elif page == "reminder":
        if st.session_state.user is None:
            st.info("Zaloguj się, aby ustawić własne przypomnienia.")
        else:
            render_reminder(st.session_state.user["id"])
    elif page == "fms_history":
        render_fms_history(st.session_state.user)
    elif page == "profile":
        render_profile()




if __name__ == "__main__":
    main()
