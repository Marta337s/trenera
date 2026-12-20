"""Publiczna biblioteka ruchu."""
import streamlit as st
from exercise_data import ROOT, load_exercises, filter_by_body_part, filter_by_category


def render_library():
    if st.button('← Strona główna', key='library_back'):
        st.session_state.page = 'home'
        st.rerun()
    st.header('Biblioteka ćwiczeń')
    st.caption('Poznaj pięć wzorców ruchowych inspirowanych Quick Screen. Bez logowania.')
    exercises = load_exercises()
    a, b = st.columns(2)
    body = a.selectbox('Obszar ciała', ['Wszystkie'] + sorted({e['body_part'] for e in exercises}))
    category = b.selectbox('Rodzaj ruchu', ['Wszystkie'] + sorted({e['category'] for e in exercises}))
    if body != 'Wszystkie':
        exercises = filter_by_body_part(body)
    if category != 'Wszystkie':
        ids = {e['id'] for e in filter_by_category(category)}
        exercises = [e for e in exercises if e['id'] in ids]
    st.caption(f'Wyniki: {len(exercises)} / {len(load_exercises())}')
    if not exercises:
        st.info('Brak ćwiczeń spełniających wybrane kryteria.')
    for i in range(0, len(exercises), 3):
        for col, ex in zip(st.columns(3), exercises[i:i+3]):
            with col:
                with st.container(border=True):
                    st.image(str(ROOT / ex['image']), width=240)
                    st.markdown(f"**{ex['name']}**")
                    st.caption(ex['english_name'])
                    st.markdown(f"**{ex['body_part']}** · {ex['category']}")
                    st.write(ex['description'])
                    with st.expander('Instrukcja'):
                        for n, step in enumerate(ex['steps'], 1):
                            st.write(f'{n}. {step}')
                    with st.expander('Najczęstsze błędy'):
                        for error in ex['common_errors']:
                            st.write(f'• {error}')
                    st.caption('Analiza Quick Screen: jeszcze niedostępna' if not ex['analysis_supported'] else 'Analiza dostępna')
    st.caption('Miniatury: autorskie schematy punktów pozy, nie wyniki MediaPipe ani wzorce prawidłowej techniki.')
    st.info('Materiał edukacyjny, nie jest oficjalnym testem FMS ani diagnozą. Przerwij ruch w razie bólu.')
    st.markdown('[Informacje o Quick Screen](https://info.functionalmovement.com/qs-welcome)')
