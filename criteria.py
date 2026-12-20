"""
Rejestr ćwiczeń protokołu FMS Quick Screen (kat. danych).

Ten moduł definiuje, w sposób niezależny od interfejsu, które ćwiczenia
FMS Quick Screen obsługuje aplikacja, jakie filmy (płaszczyzny) są wymagane,
jakie są wytyczne nagrywania oraz jakie parametry biomechaniczne podlegają
ocenie (zgodnie z plikiem „Kryteria oceny przysiadu”).

Struktura jest przygotowana pod rozbudowę o kolejne testy FMS Quick Screen
(ToeTouch, Shoulder Mobility, Rotation, Balance). Na chwilę obecną
aktywny jest wyłącznie test „Przysiad” (Deep Squat), ale dodanie kolejnego
testu wymaga jedynie wpisania nowego rekordu do słownika EXERCISES.
"""

# === WYTYCZNE NAGRANIA (wspólne dla testów wymagających ruchu) ===
# Tekst pochodzi z pliku „Kryteria oceny przysiadu.pdf” (sekcja „Wytyczne
# dotyczące nagrania filmu”) i jest wyświetlany użytkownikowi po wyborze
# ćwiczenia, zanim wgra filmy.

GENERAL_RECORDING_TIPS = [
    "Ustaw telefon nieruchomo (np. na statywie) na wysokości bioder lub kolan "
    "osoby ćwiczącej, zachowując kąt 90° względem podłoża, aby uniknąć "
    "zniekształceń perspektywy.",
    "W kadrze musi mieścić się cała sylwetka – od stóp (wraz z podłogą) aż po "
    "dłonie i kijek (laskę gimnastyczną) uniesione nad głową.",
    "Załóż przylegające do ciała ubranie (krótkie spodenki i dopasowaną "
    "koszulkę) oraz ćwicz boso lub w płaskim obuwiu na kontrastującym, "
    "jednolitym tle. Luźna odzież maskuje ustawienie miednicy, odcinka "
    "lędźwiowego i kolan.",
    "Nagraj kilka (np. 3) powtórzeń w każdej płaszczyźnie – algorytm sam "
    "zliczy liczbę prawidłowo wykonanych powtórzeń.",
]

# === DEFINICJA ĆWICZEŃ ===
# Klucz: identyfikator ćwiczenia używany w całej aplikacji.
#   name              – nazwa wyświetlana
#   icon              – ikona
#   needs_sagittal    – czy wymaga filmu w płaszczyźnie strzałkowej (bocznej)
#   needs_frontal     – czy wymaga filmu w płaszczyźnie czołowej (przedniej)
#   planes            – opisy sekcji wgrywania filmów
#   guidelines        – wytyczne nagrania specyficzne dla testu
#   parameters        – zbiór parametrów biomechanicznych (klucz -> opis),
#                       używany do budowy JSON z wynikami i do oceny LLM

EXERCISES = {
    "przysiad": {
        "key": "przysiad",
        "name": "Przysiad",
        "name_en": "Deep Squat (FMS)",
        "icon": "🦵",
        "needs_sagittal": True,
        "needs_frontal": True,
        "planes": {
            "sagittal": {
                "label": "Film w płaszczyźnie strzałkowej (widok z boku)",
                "help": ("Bokiem do kamery. Oznacz, która strona ciała znajduje "
                         "się bliżej kamery."),
            },
            "frontal": {
                "label": "Film w płaszczyźnie czołowej (widok z przodu)",
                "help": "Przodem do kamery.",
            },
        },
        "guidelines": [
            "Nagraj osobno 3 powtórzenia z profilu (bokiem do kamery) oraz "
            "3 powtórzenia przodem do kamery.",
            "Pozycja wyjściowa: stopy na szerokość barków, palce prosto do "
            "przodu, kijek na czubku głowy, łokcie pod kątem 90°, następnie "
            "wyciśnij kijek pionowo nad głowę (łokcie w pełni wyprostowane).",
            "Wykonaj powolny przysiad tak głęboko, jak to możliwe, zatrzymaj "
            "ruch na 1 sekundę w dolnej pozycji i wróć do góry.",
            "Jeśli pięty odrywają się od podłoża lub tułów mocno pochyla się "
            "do przodu, nagraj drugą serię z podkładką (ok. 5 cm) pod piętami "
            "i zaznacz ten fakt w aplikacji.",
        ],
        "parameters": {
            "sagittal": {
                "squat_depth_deg": "Głębokość przysiadu – nachylenie kości udowej "
                                   "względem poziomu (wartość ujemna = biodro "
                                   "poniżej kolana; normatywnie ok. -5° do -20°).",
                "knee_flexion_deg": "Zgięcie w stawie kolanowym (115°–135° "
                                    "lub kąt wewnętrzny 45°–65°).",
                "hip_flexion_deg": "Zgięcie w stawie biodrowym (110°–130°).",
                "ankle_dorsiflexion_deg": "Zgięcie grzbietowe stawu skokowego "
                                          "(pochylenie piszczeli od pionu, "
                                          "35°–45°).",
                "trunk_inclination_deg": "Nachylenie tułowia od pionu "
                                         "(35°–45°; różnica względem piszczeli "
                                         "≤ 5°–10°).",
                "tibia_trunk_diff_deg": "Różnica pochylenia tułowia i piszczeli "
                                        "(zasada równoległości, ≤ 5°–10°).",
                "shoulder_flexion_deg": "Zgięcie w stawie ramiennym (170°–180°).",
                "elbow_angle_deg": "Kąt w stawie łokciowym (175°–180°).",
                "trunk_thigh_parallel_deg": "Równoległość tułowia i kości "
                                            "udowej (kontrola miednicy).",
            },
            "frontal": {
                "fppa_deg": "Frontal Plane Projection Angle – kąt koślawości "
                            "kolana (0° do ±5°).",
                "shoulder_leveling_deg": "Poziomowanie kijka i obręczy barkowej "
                                         "względem poziomu (0° ± 3°).",
                "pelvis_leveling_deg": "Poziomowanie miednicy (ASIS) względem "
                                       "poziomu (0° ± 3°).",
                "hip_shift_deg": "Przesunięcie boczne tułowia (hip shift) "
                                 "od pionu (≤ 3°–5°).",
            },
        },
        # Informacje dodatkowe przekazywane do analizatora / oceny LLM.
        "clinical_notes": (
            "Nadmierne pochylenie tułowia w przód wskazuje na ograniczenie "
            "zgięcia grzbietowego w stawie skokowym lub brak mobilności w "
            "odcinku piersiowym. Oderwanie pięt oznacza ograniczenie ruchomości "
            "stawu skokowego. Koślawienie kolan (valgus collapse) wskazuje na "
            "problem z kontrolą kolana. Podwinięcie miednicy (butt wink) "
            "wskazuje na brak kontroli odcinka lędźwiowego."
        ),
        "fms_scale": (
            "3 pkt: wszystkie parametry spełnione na płaskim podłożu; "
            "2 pkt: wszystkie parametry spełnione dopiero z podkładką pod pięty; "
            "1 pkt: brak wymaganej głębokości lub utrata osiowości mimo "
            "podkładki; 0 pkt: pojawienie się bólu."
        ),
    },
    # --- Testy FMS Quick Screen, które zostaną dodane w przyszłości ---
    # "toe_touch": {...},
    # "shoulder_mobility": {...},
    # "rotation": {...},
    # "balance": {...},
}


def get_exercise(key: str):
    """Zwraca rekord ćwiczenia lub ValueError, jeśli nie istnieje."""
    if key not in EXERCISES:
        raise ValueError(f"Nieznane ćwiczenie: {key}")
    return EXERCISES[key]
