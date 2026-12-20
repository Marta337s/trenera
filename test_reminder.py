import tempfile
from datetime import datetime
from pathlib import Path

import pytest
from reminder_data import (DEFAULT_SETTINGS, load_settings, next_reminder,
                           save_settings, validate_settings)

WEEK = {'enabled': True, 'time': '10:00', 'days': [0, 1, 2, 3, 4]}  # pn-pt, 10:00


def test_default_settings_for_new_user():
    with tempfile.TemporaryDirectory() as d:
        assert load_settings('anna', Path(d) / 's.json') == DEFAULT_SETTINGS


def test_save_and_load():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / 's.json'
        save_settings('anna', {'enabled': True, 'time': '08:30', 'days': [0, 4]}, path)
        assert load_settings('anna', path) == {'enabled': True, 'time': '08:30', 'days': [0, 4]}


def test_users_are_separate():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / 's.json'
        save_settings('anna', {'enabled': True, 'time': '08:30', 'days': [0]}, path)
        save_settings('jan', {'enabled': True, 'time': '15:00', 'days': [2]}, path)
        assert load_settings('anna', path)['time'] == '08:30'
        assert load_settings('jan', path)['time'] == '15:00'


@pytest.mark.parametrize('bad_time', ['25:00', '10:7', 'abc'])
def test_invalid_time(bad_time):
    with pytest.raises(ValueError):
        validate_settings({'enabled': True, 'time': bad_time, 'days': [0]})


def test_enabled_without_days():
    with pytest.raises(ValueError):
        validate_settings({'enabled': True, 'time': '10:00', 'days': []})


def test_disabled_reminder_has_no_next_date():
    assert next_reminder(dict(WEEK, enabled=False), datetime(2026, 12, 7, 9, 0)) is None


def test_next_reminder_today():
    # poniedziałek 07.12.2026, 09:00 -> jeszcze dziś o 10:00
    assert next_reminder(WEEK, datetime(2026, 12, 7, 9, 0)) == datetime(2026, 12, 7, 10, 0)


def test_next_reminder_next_day_after_time():
    # poniedziałek 10:30 -> wtorek 10:00
    assert next_reminder(WEEK, datetime(2026, 12, 7, 10, 30)) == datetime(2026, 12, 8, 10, 0)


def test_next_reminder_skips_weekend():
    # piątek 11.12.2026 po 10:00 -> poniedziałek 14.12.2026
    assert next_reminder(WEEK, datetime(2026, 12, 11, 12, 0)) == datetime(2026, 12, 14, 10, 0)
