"""Ustawienia przypomnienia o przerwie (US-07), niezależne od interfejsu."""
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETTINGS_FILE = ROOT / 'reminder_settings.json'
DAY_NAMES = ['poniedziałek', 'wtorek', 'środa', 'czwartek', 'piątek', 'sobota', 'niedziela']
DAY_SHORT = ['Pn', 'Wt', 'Śr', 'Cz', 'Pt', 'So', 'Nd']
DEFAULT_SETTINGS = {'enabled': False, 'time': '10:00', 'days': [0, 1, 2, 3, 4]}
_TIME_RE = re.compile(r'^([01]\d|2[0-3]):[0-5]\d$')


def validate_settings(settings: dict) -> dict:
    """Zwraca oczyszczone ustawienia albo zgłasza ValueError."""
    time_text = settings.get('time')
    if not isinstance(time_text, str) or not _TIME_RE.match(time_text):
        raise ValueError('Godzina musi mieć format GG:MM (00:00-23:59).')
    if int(time_text[-2:]) % 5:
        raise ValueError('Wybierz godzinę w interwale pięciominutowym.')
    days = settings.get('days', [])
    if not all(isinstance(d, int) and 0 <= d <= 6 for d in days):
        raise ValueError('Dni tygodnia muszą być liczbami 0-6.')
    days = sorted(set(days))
    enabled = bool(settings.get('enabled', False))
    if enabled and not days:
        raise ValueError('Wybierz co najmniej jeden dzień przypomnienia.')
    return {'enabled': enabled, 'time': time_text, 'days': days}


def load_settings(user_key: str, path: Path = SETTINGS_FILE) -> dict:
    """Ustawienia użytkownika albo domyślne (brak pliku, brak wpisu lub uszkodzony plik)."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        return validate_settings(data[user_key])
    except (OSError, ValueError, KeyError, TypeError):
        return dict(DEFAULT_SETTINGS, days=list(DEFAULT_SETTINGS['days']))


def save_settings(user_key: str, settings: dict, path: Path = SETTINGS_FILE) -> dict:
    """Waliduje i zapisuje ustawienia użytkownika. Ustawienia innych osób zostają bez zmian."""
    clean = validate_settings(settings)
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            data = {}
    except (OSError, ValueError):
        data = {}
    data[user_key] = clean
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    return clean


def next_reminder(settings: dict, now: datetime | None = None) -> datetime | None:
    """Najbliższy termin przypomnienia (ściśle po 'now') albo None, gdy wyłączone."""
    clean = validate_settings(settings)
    if not clean['enabled']:
        return None
    now = now or datetime.now()
    hour, minute = map(int, clean['time'].split(':'))
    for offset in range(8):
        candidate = (now + timedelta(days=offset)).replace(hour=hour, minute=minute, second=0, microsecond=0)
        if candidate.weekday() in clean['days'] and candidate > now:
            return candidate
    return None


def format_reminder(moment: datetime) -> str:
    return f"{DAY_NAMES[moment.weekday()]}, {moment:%d.%m.%Y}, godz. {moment:%H:%M}"
