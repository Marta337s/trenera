"""
Integracja z darmowym modelem LLM (Google AI Studio – Gemini 2.5 Flash).

Moduł przekazuje do modelu: parametry biomechaniczne obu filmów, metadane
(użycie podkładki, ból, strona bliżej kamery) oraz wytyczne / noty kliniczne
z protokołu FMS, a w odpowiedzi otrzymuje tekstową ocenę jakości przysiadu.

Klucz API jest pobierany (w kolejności):
  1. zmienna środowiskowa GOOGLE_API_KEY / GEMINI_API_KEY
  2. st.secrets["GOOGLE_API_KEY"] (dla aplikacji Streamlit)
  3. plik .env w katalogu aplikacji

Jeśli klucz nie zostanie znaleziony, moduł działa w trybie „offline”
(bez wywołania modelu) i zwraca komunikat informacyjny – aplikacja
nadal pokaże wyniki biomechaniczne oraz klatki.
"""

import os

try:
    from google import genai
    from google.genai import types
    _GENAI_AVAILABLE = True
except Exception:  # pragma: no cover
    genai = None
    types = None
    _GENAI_AVAILABLE = False

MODEL_NAME = "gemini-3.5-flash-lite"

MAX_CHARS = 500  # limit długości zwracanego tekstu oceny


def _resolve_api_key(secrets=None) -> str:
    """Zwraca klucz API Gemini lub pusty string."""
    for env in ("GOOGLE_API_KEY", "GEMINI_API_KEY", "GEMINI_FLASH_API_KEY"):
        val = os.environ.get(env)
        if val:
            return val.strip()
            
    # Bezpieczne sprawdzenie secrets od Streamlit (bez błędu przy braku pliku secrets.toml)
    try:
        if secrets is not None:
            for key in ("GOOGLE_API_KEY", "GEMINI_API_KEY"):
                val = secrets.get(key)
                if val:
                    return str(val).strip()
    except Exception:
        pass

    # plik .env
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        if k.strip() in ("GOOGLE_API_KEY", "GEMINI_API_KEY"):
                            return v.strip().strip('"').strip("'")
        except Exception:
            pass
    return ""



def _truncate(text: str, limit: int = MAX_CHARS) -> str:
    """Obcina tekst do zadanej liczby znaków (bez łamania wyrazów w środku)."""
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    # cofnij do ostatniej spacji, by nie przeciąć wyrazu
    last_space = cut.rfind(" ")
    if last_space > limit * 0.6:
        cut = cut[:last_space]
    return cut.rstrip() + "…"


def build_prompt(results_json: dict, exercise_criteria: dict) -> str:
    """
    Buduje prompt dla modelu na podstawie wyników analizy i kryteriów.
    Zwraca tekst promptu (bez modelu).
    """
    m = results_json.get("metadata", {})
    meta_lines = [
        f"- Ćwiczenie: {m.get('exercise_name', 'Przysiad (Deep Squat FMS)')}",
        f"- Podkładka pod piętami: {'tak' if m.get('heel_pad') else 'nie'}",
        f"- Ból podczas ruchu: {'tak' if m.get('pain') else 'nie'}",
        f"- Strona bliżej kamery (płaszczyzna strzałkowa): {m.get('side_label', 'nie podano')}",
        f"- Liczba powtórzeń (strzałkowa/czołowa): "
        f"{results_json['rep_count'].get('sagittal')}/{results_json['rep_count'].get('frontal')}",
    ]
    sag = results_json["planes"]["sagittal"]["parameters_lowest"]
    fro = results_json["planes"]["frontal"]["parameters_lowest"]

    params_s = "\n".join(f"  {k}: {v}" for k, v in sag.items()) or "  (brak danych)"
    params_f = "\n".join(f"  {k}: {v}" for k, v in fro.items()) or "  (brak danych)"

    normal = {
        "squat_depth_deg": "-5 do -20 (biodro poniżej kolana)",
        "knee_flexion_deg": "115-135 (lub wewn. 45-65)",
        "hip_flexion_deg": "110-130",
        "ankle_dorsiflexion_deg": "35-45",
        "trunk_inclination_deg": "35-45",
        "tibia_trunk_diff_deg": "<=5-10",
        "shoulder_flexion_deg": "170-180",
        "elbow_angle_deg": "175-180",
        "trunk_thigh_parallel_deg": "kontrola miednicy",
        "fppa_deg": "0 do ±5",
        "shoulder_leveling_deg": "0 ±3",
        "pelvis_leveling_deg": "0 ±3",
        "hip_shift_deg": "<=3-5",
    }
    normal_lines = "\n".join(f"  {k}: {v}" for k, v in normal.items())

    return (
        "Jesteś fizjoterapeutą oceniającym jakość przysiadu głębokiego według "
        "protokołu FMS Quick Screen. Poniżej podano zmierzone parametry "
        "biomechaniczne (z najniższej pozycji przysiadu, średnie z klatek) "
        "z płaszczyzny strzałkowej i czołowej. Oceń poprawność techniki i "
        "wskaż aspekty kliniczne (np. ograniczony zakres ruchomości stawu "
        "skokowego, koślawienie kolan, kontrolę miednicy, mobilność obręczy "
        "barkowej). Odnieś się do norm i, jeśli to możliwe, zaproponuj punktację "
        "FMS. Odpowiedź maksymalnie 500 znaków, po polsku, zwięźle.\n\n"
        "METADANE:\n" + "\n".join(meta_lines) + "\n\n"
        "NORMY KĄTOWE (dla referencji):\n" + normal_lines + "\n\n"
        "PARAMETRY – PŁASZCZYZNA STRZAŁKOWA:\n" + params_s + "\n\n"
        "PARAMETRY – PŁASZCZYZNA CZOŁOWA:\n" + params_f + "\n\n"
        "NOTY KLINICZNE:\n" + exercise_criteria.get("clinical_notes", "") + "\n\n"
        "SKALA FMS:\n" + exercise_criteria.get("fms_scale", "")
    )


def evaluate_squat(
    results_json: dict,
    exercise_criteria: dict,
    secrets=None,
) -> dict:
    """
    Wywołuje Gemini 2.5 Flash z promptem zbudowanym na podstawie wyników.

    Zwraca słownik:
      {"status": "ok"|"offline"|"error", "text": str, "truncated": bool}
    """
    api_key = _resolve_api_key(secrets)

    if not api_key:
        return {
            "status": "offline",
            "text": (
                "Brak skonfigurowanego klucza API Google AI Studio. Ustaw "
                "zmienną środowiskową GOOGLE_API_KEY lub wpisz ją w "
                "Streamlit Secrets, aby włączyć ocenę LLM. Wyniki "
                "biomechaniczne są dostępne poniżej."
            ),
            "truncated": False,
        }

    if not _GENAI_AVAILABLE:
        return {
            "status": "error",
            "text": (
                "Biblioteka google-genai nie jest zainstalowana. "
                "Zainstaluj ją poleceniem: pip install google-genai "
                "lub dodaj do requirements.txt."
            ),
            "truncated": False,
        }

    prompt = build_prompt(results_json, exercise_criteria)

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                max_output_tokens=300,
            ),
        )
        raw = getattr(response, "text", "") or ""
        truncated = len(raw.strip()) > MAX_CHARS
        return {
            "status": "ok",
            "text": _truncate(raw, MAX_CHARS),
            "truncated": truncated,
        }
    except Exception as exc:  # pragma: no cover
        return {
            "status": "error",
            "text": f"Błąd wywołania modelu LLM: {exc}",
            "truncated": False,
        }
