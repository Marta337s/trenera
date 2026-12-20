"""Motywacja do ćwiczeń (SCRUM-29): baza propozycji i strona w aplikacji."""

CATEGORIES = ["Na start", "Gdy brak czasu", "Gdy brak chęci", "Regularność"]

TIPS = [
    {"kategoria": "Na start", "tytul": "Zacznij od jednego ćwiczenia",
     "opis": "Wybierz jedno proste ćwiczenie i zrób je dziś. Mały start łatwiej zamienić w nawyk niż duży plan."},
    {"kategoria": "Na start", "tytul": "Przygotuj miejsce",
     "opis": "Zostaw matę lub wolny kawałek podłogi w widocznym miejscu. Im mniej przygotowań, tym łatwiej zacząć."},
    {"kategoria": "Na start", "tytul": "Ustal stałą porę",
     "opis": "Powiąż ćwiczenia z punktem dnia, np. porannej kawy lub przerwy po południu, i ustaw przypomnienie w aplikacji."},
    {"kategoria": "Gdy brak czasu", "tytul": "Dwie minuty wystarczą",
     "opis": "Krótkie rozciąganie karku i barków przy biurku też się liczy. Lepiej zrobić mało niż wcale."},
    {"kategoria": "Gdy brak czasu", "tytul": "Przerwa co godzinę",
     "opis": "Co 30–60 minut siedzenia wstań, przejdź kilka kroków i rozciągnij się. To chwila, która pomaga oderwać się od ekranu."},
    {"kategoria": "Gdy brak czasu", "tytul": "Połącz z codziennymi czynnościami",
     "opis": "Rozciągaj się, czekając na wodę w czajniku albo na początek spotkania online."},
    {"kategoria": "Gdy brak chęci", "tytul": "Obiecaj sobie tylko początek",
     "opis": "Powiedz sobie, że zrobisz jedno powtórzenie. Najtrudniej jest zacząć, potem zwykle łatwiej kontynuować."},
    {"kategoria": "Gdy brak chęci", "tytul": "Pomyśl o samopoczuciu po ćwiczeniu",
     "opis": "Przypomnij sobie, jak czujesz się po rozciąganiu: mniej napięty kark, lżejsze plecy."},
    {"kategoria": "Gdy brak chęci", "tytul": "Ćwicz z kimś",
     "opis": "Umów się ze znajomym lub współpracownikiem na wspólną przerwę. Wzajemne wsparcie pomaga dotrzymać planu."},
    {"kategoria": "Regularność", "tytul": "Śledź serię dni",
     "opis": "Zaznaczaj dni, w których ćwiczysz. Widoczna seria dni z rzędu zachęca, by jej nie przerywać."},
    {"kategoria": "Regularność", "tytul": "Nagradzaj się",
     "opis": "Po tygodniu regularności zaplanuj małą nagrodę, np. spacer albo ulubioną kawę."},
    {"kategoria": "Regularność", "tytul": "Nagraj się i porównuj",
     "opis": "Nagrywaj ćwiczenia i porównuj technikę po kilku tygodniach. Widoczna poprawa motywuje."},
    {"kategoria": "Regularność", "tytul": "Wybaczaj przerwy",
     "opis": "Jeśli opuścisz dzień, wróć następnego. Jedna przerwa nie przekreśla postępów."},
]


def get_tips(category=None):
    """Propozycje motywacyjne; bez kategorii (lub 'Wszystkie') zwraca wszystkie."""
    if not category or category == "Wszystkie":
        return list(TIPS)
    return [t for t in TIPS if t["kategoria"] == category]


def render_motivation(on_back):
    """Strona „Motywacja”. on_back – funkcja powrotu na stronę główną."""
    import streamlit as st

    st.header("💪 Motywacja do ćwiczeń")
    st.caption("Sprawdzone, proste sposoby na to, by zacząć i regularnie wykonywać ćwiczenia rozciągające.")

    if st.button("Szukam motywacji do ćwiczeń", type="primary",
                 use_container_width=True, key="btn_find_motivation"):
        st.session_state.motivation_shown = True

    if st.session_state.get("motivation_shown"):
        category = st.selectbox("Sytuacja:", ["Wszystkie"] + CATEGORIES, key="motivation_category")
        tips = get_tips(category)
        st.caption(f"Propozycje: {len(tips)}")
        for tip in tips:
            st.markdown(f"**{tip['tytul']}**  \n{tip['opis']}")

    st.button("⬅️ Strona główna", on_click=on_back, use_container_width=True, key="btn_motivation_home")
