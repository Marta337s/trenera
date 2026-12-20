"""Ustawienie godziny przypomnienia o przerwie (US-07)."""
from datetime import datetime, time

import streamlit as st
import database as db
from reminder_data import (DAY_SHORT, format_reminder,
                           next_reminder)


def render_reminder(user_id: int):
    if st.button('← Strona główna', key='reminder_back'):
        st.session_state.page = 'home'
        st.rerun()
    st.header('Przypomnienie o przerwie')
    st.caption('Ustaw, o której godzinie i w jakie dni aplikacja ma Ci przypominać o krótkiej przerwie na ćwiczenia.')

    saved = db.load_reminder(user_id)
    hour, minute = map(int, saved['time'].split(':'))

    enabled = st.toggle('Przypomnienie włączone', value=saved['enabled'], key=f'reminder_enabled_{user_id}')
    chosen = st.time_input('Godzina przypomnienia', value=time(hour, minute), step=300, key=f'reminder_time_{user_id}')
    day_labels = st.multiselect(
        'Dni tygodnia', DAY_SHORT,
        default=[DAY_SHORT[d] for d in saved['days']], key=f'reminder_days_{user_id}',
    )

    if st.button('Zapisz ustawienia', key='reminder_save'):
        try:
            db.save_reminder(user_id, {
                'enabled': enabled,
                'time': chosen.strftime('%H:%M'),
                'days': [DAY_SHORT.index(label) for label in day_labels],
            })
            st.success('Ustawienia przypomnienia zapisane.')
        except ValueError as error:
            st.error(str(error))

    current = db.load_reminder(user_id)
    moment = next_reminder(current, datetime.now())
    if moment:
        st.info(f'Następne przypomnienie: {format_reminder(moment)}')
    else:
        st.info('Przypomnienie jest wyłączone.')
    st.caption('Przypomnienie jest ustawieniem w aplikacji. Aplikacja nie wysyła jeszcze powiadomień na telefon ani e-maili.')
