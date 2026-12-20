"""
Moduł analizy wideo z wykorzystaniem MediaPipe Pose Landmarker (Tasks API).
Odpowiada za:
- wykrywanie 33 punktów charakterystycznych sylwetki na klatkach wideo,
- obliczanie kątów w stawach (kolana, biodra, łokcie),
- ocenę poprawności wykonania ćwiczenia na podstawie reguł eksperckich,
- generowanie rekomendacji dotyczących poprawy techniki.

Prototyp poziomy — implementacja uproszczona, pokazująca zakres funkcjonalności.
"""

import math
import os
from dataclasses import dataclass, field

import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

# === KONFIGURACJA ===

# Ścieżka do modelu Pose Landmarker (względem tego pliku)
MODEL_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "models",
    "pose_landmarker_lite.task",
)

# Indeksy punktów charakterystycznych (identyczne jak w klasycznym MediaPipe Pose)
NOSE = 0
LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_ELBOW, RIGHT_ELBOW = 13, 14
LEFT_WRIST, RIGHT_WRIST = 15, 16
LEFT_HIP, RIGHT_HIP = 23, 24
LEFT_KNEE, RIGHT_KNEE = 25, 26
LEFT_ANKLE, RIGHT_ANKLE = 27, 28

# Połączenia do rysowania szkieletu (uproszczony zestaw)
POSE_CONNECTIONS = [
    (LEFT_SHOULDER, RIGHT_SHOULDER),
    (LEFT_SHOULDER, LEFT_HIP),
    (RIGHT_SHOULDER, RIGHT_HIP),
    (LEFT_HIP, RIGHT_HIP),
    (LEFT_SHOULDER, LEFT_ELBOW), (LEFT_ELBOW, LEFT_WRIST),
    (RIGHT_SHOULDER, RIGHT_ELBOW), (RIGHT_ELBOW, RIGHT_WRIST),
    (LEFT_HIP, LEFT_KNEE), (LEFT_KNEE, LEFT_ANKLE),
    (RIGHT_HIP, RIGHT_KNEE), (RIGHT_KNEE, RIGHT_ANKLE),
    (NOSE, LEFT_SHOULDER), (NOSE, RIGHT_SHOULDER),
]


# === STRUKTURY DANYCH ===

@dataclass
class FrameAnalysis:
    """Wynik analizy pojedynczej klatki."""
    frame_index: int
    timestamp: float
    angles: dict = field(default_factory=dict)   # nazwa kąta -> wartość w stopniach
    issues: list = field(default_factory=list)   # lista problemów wykrytych w klatce


@dataclass
class VideoAnalysisResult:
    """Zbiorczy wynik analizy wideo."""
    exercise_key: str
    total_frames: int
    analyzed_frames: int          # liczba klatek, w których wykryto sylwetkę
    rep_count: int                # szacunkowa liczba powtórzeń
    avg_angles: dict              # nazwa kąta -> średnia wartość
    issues_counter: dict          # problem -> liczba wystąpień
    recommendations: list         # lista rekomendacji tekstowych
    frame_analyses: list          # szczegółowe wyniki dla wybranych klatek
    overall_score: float          # ocena ogólna 0-100


# === FUNKCJE POMOCNICZE ===

def calculate_angle(a, b, c):
    """
    Oblicza kąt ABC (w stopniach) między trzema punktami (a, b, c),
    gdzie b jest wierzchołkiem kąta. Punkty to krotki (x, y).
    """
    a = np.array(a)
    b = np.array(b)
    c = np.array(c)

    radians = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(a[1] - b[1], a[0] - b[0])
    angle = abs(math.degrees(radians))
    if angle > 180.0:
        angle = 360.0 - angle
    return angle


def get_landmark_coords(landmarks, landmark_id, width, height):
    """Konwertuje landmark MediaPipe Tasks (NormalizedLandmark) na piksele (x, y)."""
    lm = landmarks[landmark_id]
    return (lm.x * width, lm.y * height)


def create_landmarker():
    """
    Tworzy instancję PoseLandmarker w trybie VIDEO.
    Rzuca czytelny błąd, gdy brakuje pliku modelu.
    """
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Brak pliku modelu: {MODEL_PATH}\n"
            "Pobierz model (pose_landmarker_lite.task) ze strony MediaPipe i umieść "
            "go w podkatalogu models/."
        )

    base_options = mp_python.BaseOptions(model_asset_path=MODEL_PATH)
    options = mp_vision.PoseLandmarkerOptions(
        base_options=base_options,
        running_mode=mp_vision.RunningMode.VIDEO,
        num_poses=1,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    return mp_vision.PoseLandmarker.create_from_options(options)


# === REGUŁY OCENY DLA ĆWICZEŃ ===
# Struktura reguły:
#   angle_name     — nazwa kąta pokazywana w UI
#   compute        — lambda (landmarks, width, height) -> kąt w stopniach
#   ok_range       — (min, max) zakres uznawany za prawidłowy
#   issue          — opis problemu, gdy kąt poza zakresem
#   recommendation — tekst rekomendacji

RULES = {
    "przysiad": [
        {
            "angle_name": "Kolano (lewe)",
            "compute": lambda lm, w, h: calculate_angle(
                get_landmark_coords(lm, LEFT_HIP, w, h),
                get_landmark_coords(lm, LEFT_KNEE, w, h),
                get_landmark_coords(lm, LEFT_ANKLE, w, h),
            ),
            "ok_range": (70, 110),
            "issue": "Kąt w kolanie poza zakresem — zbyt płytki przysiad lub przeprost",
            "recommendation": "Schodź głębiej w przysiad, aż uda będą ok. równoległe do podłogi.",
        },
        {
            "angle_name": "Biodro (lewe)",
            "compute": lambda lm, w, h: calculate_angle(
                get_landmark_coords(lm, LEFT_SHOULDER, w, h),
                get_landmark_coords(lm, LEFT_HIP, w, h),
                get_landmark_coords(lm, LEFT_KNEE, w, h),
            ),
            "ok_range": (60, 120),
            "issue": "Zbyt małe zgięcie bioder — prawdopodobne nadmierne pochylenie tułowia",
            "recommendation": "Utrzymuj tułów bardziej pionowo; wypychaj biodra do tyłu zamiast się pochylać.",
        },
    ],
    "pompka": [
        {
            "angle_name": "Łokieć (prawy)",
            "compute": lambda lm, w, h: calculate_angle(
                get_landmark_coords(lm, RIGHT_SHOULDER, w, h),
                get_landmark_coords(lm, RIGHT_ELBOW, w, h),
                get_landmark_coords(lm, RIGHT_WRIST, w, h),
            ),
            "ok_range": (60, 120),
            "issue": "Niepełne zgięcie łokci — zbyt płytkie opuszczenie tułowia",
            "recommendation": "Opuszczaj klatkę piersiową tuż nad podłogę (kąt w łokciu ok. 90°).",
        },
        {
            "angle_name": "Linia ciała (bark-biodro-kostka)",
            "compute": lambda lm, w, h: calculate_angle(
                get_landmark_coords(lm, RIGHT_SHOULDER, w, h),
                get_landmark_coords(lm, RIGHT_HIP, w, h),
                get_landmark_coords(lm, RIGHT_ANKLE, w, h),
            ),
            "ok_range": (150, 200),
            "issue": "Ciało nie tworzy prostej linii — opadające lub uniesione biodra",
            "recommendation": "Napnij brzuch i pośladki; utrzymuj prostą linię od głowy do pięt.",
        },
    ],
    "podciagniecie": [
        {
            "angle_name": "Łokieć (prawy)",
            "compute": lambda lm, w, h: calculate_angle(
                get_landmark_coords(lm, RIGHT_SHOULDER, w, h),
                get_landmark_coords(lm, RIGHT_ELBOW, w, h),
                get_landmark_coords(lm, RIGHT_WRIST, w, h),
            ),
            "ok_range": (30, 90),
            "issue": "Niepełne zgięcie ramion — brak pełnego podciągnięcia",
            "recommendation": "Podciągnij się, aż broda znajdzie się nad drążkiem (łokcie mocno zgięte).",
        },
        {
            "angle_name": "Linia ciała (bark-biodro-kolano)",
            "compute": lambda lm, w, h: calculate_angle(
                get_landmark_coords(lm, RIGHT_SHOULDER, w, h),
                get_landmark_coords(lm, RIGHT_HIP, w, h),
                get_landmark_coords(lm, RIGHT_KNEE, w, h),
            ),
            "ok_range": (150, 200),
            "issue": "Bujanie ciałem (kipping) — ciało nie w linii",
            "recommendation": "Napnij core i utrzymuj stabilną, wyprostowaną sylwetkę podczas podciągania.",
        },
    ],
    "bieg": [
        {
            "angle_name": "Kolano (lewe)",
            "compute": lambda lm, w, h: calculate_angle(
                get_landmark_coords(lm, LEFT_HIP, w, h),
                get_landmark_coords(lm, LEFT_KNEE, w, h),
                get_landmark_coords(lm, LEFT_ANKLE, w, h),
            ),
            "ok_range": (100, 180),
            "issue": "Nieprawidłowy kąt w kolanie — możliwy overstriding",
            "recommendation": "Skróć krok i ląduj stopą bliżej środka ciężkości ciała.",
        },
        {
            "angle_name": "Biodro (lewe)",
            "compute": lambda lm, w, h: calculate_angle(
                get_landmark_coords(lm, LEFT_SHOULDER, w, h),
                get_landmark_coords(lm, LEFT_HIP, w, h),
                get_landmark_coords(lm, LEFT_KNEE, w, h),
            ),
            "ok_range": (150, 200),
            "issue": "Nadmierne pochylenie tułowia",
            "recommendation": "Utrzymuj lekki, naturalny skłon (ok. 5-10°) bez zaokrąglania pleców.",
        },
    ],
}


# === GŁÓWNA LOGIKA ANALIZY ===

def analyze_video(video_path: str, exercise_key: str, max_frames: int = 300) -> VideoAnalysisResult:
    """
    Analizuje nagranie wideo pod kątem wykonania danego ćwiczenia.

    Args:
        video_path: ścieżka do pliku wideo
        exercise_key: klucz ćwiczenia (przysiad, pompka, podciagniecie, bieg)
        max_frames: limit analizowanych klatek (wydajność prototypu)

    Returns:
        VideoAnalysisResult — wynik analizy z rekomendacjami.
    """
    rules = RULES.get(exercise_key, [])
    cap = cv2.VideoCapture(video_path)

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    if fps <= 0:
        fps = 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    frame_analyses = []
    issue_counter = {}
    angle_sums = {}
    angle_counts = {}
    analyzed = 0
    frame_idx = 0

    landmarker = create_landmarker()

    try:
        while cap.isOpened() and frame_idx < max_frames:
            ret, frame = cap.read()
            if not ret:
                break

            # Analiza co 3. klatkę (przyspieszenie prototypu)
            if frame_idx % 3 != 0:
                frame_idx += 1
                continue

            h, w = frame.shape[:2]
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))

            # Timestampy muszą rosnąć monotonicznie (tryb VIDEO)
            timestamp_ms = int(frame_idx / fps * 1000)
            result = landmarker.detect_for_video(mp_image, timestamp_ms)

            if result.pose_landmarks:
                analyzed += 1
                lm = result.pose_landmarks[0]

                angles = {}
                issues = []

                for rule in rules:
                    try:
                        angle = rule["compute"](lm, w, h)
                    except (KeyError, IndexError, ValueError, TypeError):
                        continue

                    angles[rule["angle_name"]] = angle
                    angle_sums[rule["angle_name"]] = angle_sums.get(rule["angle_name"], 0.0) + angle
                    angle_counts[rule["angle_name"]] = angle_counts.get(rule["angle_name"], 0) + 1

                    lo, hi = rule["ok_range"]
                    if angle < lo or angle > hi:
                        issues.append(rule["issue"])
                        issue_counter[rule["issue"]] = issue_counter.get(rule["issue"], 0) + 1

                frame_analyses.append(
                    FrameAnalysis(
                        frame_index=frame_idx,
                        timestamp=frame_idx / fps,
                        angles=angles,
                        issues=issues,
                    )
                )

            frame_idx += 1
    finally:
        cap.release()
        landmarker.close()

    # --- Statystyki uśrednione ---
    avg_angles = {name: angle_sums[name] / angle_counts[name] for name in angle_sums}

    # --- Szacowanie liczby powtórzeń ---
    rep_count = estimate_reps(frame_analyses, rules)

    # --- Rekomendacje ---
    recommendations = build_recommendations(exercise_key, issue_counter, analyzed)

    # --- Ocena ogólna (odsetek sprawdzeń w normie) ---
    total_rule_checks = sum(angle_counts.get(r["angle_name"], 0) for r in rules)
    total_issues = sum(issue_counter.values())
    if total_rule_checks > 0:
        overall_score = max(0.0, 100.0 * (1 - total_issues / total_rule_checks))
    else:
        overall_score = 0.0

    return VideoAnalysisResult(
        exercise_key=exercise_key,
        total_frames=total_frames,
        analyzed_frames=analyzed,
        rep_count=rep_count,
        avg_angles=avg_angles,
        issues_counter=issue_counter,
        recommendations=recommendations,
        frame_analyses=frame_analyses[:50],  # szczegóły dla pierwszych 50 klatek (prototyp)
        overall_score=round(overall_score, 1),
    )


def estimate_reps(frame_analyses, rules) -> int:
    """
    Uproszczone szacowanie liczby powtórzeń na podstawie zmienności kąta
    w głównym stawie (pierwsza reguła). Prototypowa heurystyka.
    """
    if not frame_analyses or not rules:
        return 0

    main_angle = rules[0]["angle_name"]
    values = [fa.angles[main_angle] for fa in frame_analyses if main_angle in fa.angles]
    if len(values) < 6:
        return 0

    # Wygładzenie prostą średnią kroczącą
    smoothed = np.convolve(values, np.ones(3) / 3, mode="valid")

    # Zliczanie cykli: przejścia poniżej/ponad próg środkowy
    threshold = (np.min(smoothed) + np.max(smoothed)) / 2
    below = smoothed < threshold

    reps = 0
    for i in range(1, len(below)):
        if below[i - 1] and not below[i]:  # wyjście z dołu — koniec powtórzenia
            reps += 1

    return reps


def build_recommendations(exercise_key, issue_counter, analyzed_frames) -> list:
    """Buduje listę rekomendacji na podstawie wykrytych problemów."""
    if analyzed_frames == 0:
        return [
            "Nie udało się wykryć sylwetki na nagraniu. Upewnij się, że:",
            "• cała sylwetka jest widoczna w kadrze,",
            "• nagranie jest dobrze oświetlone,",
            "• kamera stoi stabilnie z boku lub z przodu.",
        ]

    if not issue_counter:
        return [
            "✅ Świetna robota! Nie wykryto istotnych odchyleń od prawidłowej techniki.",
            "Kontynuuj trening z obecną techniką i stopniowo zwiększaj obciążenie.",
        ]

    recommendations = []
    # Sortowanie problemów wg częstości występowania
    sorted_issues = sorted(issue_counter.items(), key=lambda x: -x[1])

    for issue, count in sorted_issues:
        rec = next(
            (r["recommendation"] for r in RULES.get(exercise_key, []) if r["issue"] == issue),
            None,
        )
        pct = 100.0 * count / analyzed_frames
        recommendations.append(
            f"⚠️ {issue} (w {pct:.0f}% analizowanych klatek)\n   → {rec or 'Skonsultuj technikę z trenerem.'}"
        )

    return recommendations


def draw_pose_on_frame(frame, landmarks, rules, width, height):
    """
    Rysuje szkielet i kąty na klatce (OpenCV — bez zależności od drawing_utils).
    Zwraca klatkę BGR z naniesioną wizualizacją.
    """
    points = []
    for lm in landmarks:
        points.append((int(lm.x * width), int(lm.y * height)))

    # Połączenia (linie)
    for start, end in POSE_CONNECTIONS:
        cv2.line(frame, points[start], points[end], (0, 255, 255), 2)

    # Punkty (kółka)
    for pt in points:
        cv2.circle(frame, pt, 4, (255, 255, 255), -1)
        cv2.circle(frame, pt, 4, (0, 200, 255), 1)

    # Kąty i statusy reguł
    y_offset = 30
    for rule in rules:
        try:
            angle = rule["compute"](landmarks, width, height)
        except (KeyError, IndexError, ValueError, TypeError):
            continue
        lo, hi = rule["ok_range"]
        ok = lo <= angle <= hi
        cv2.putText(
            frame,
            f"{rule['angle_name']}: {angle:.0f}° {'OK' if ok else 'POZA ZAKRESEM'}",
            (10, y_offset),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55,
            (0, 255, 0) if ok else (0, 0, 255),
            2,
        )
        y_offset += 26

    return frame


def generate_annotated_frames(video_path: str, exercise_key: str, max_frames: int = 150):
    """
    Generuje klatki z narysowanym szkieletem (do podglądu w aplikacji).
    Zwraca listę krotek (frame_index, jpeg_bytes).
    """
    rules = RULES.get(exercise_key, [])
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    if fps <= 0:
        fps = 30.0

    annotated = []
    frame_idx = 0
    landmarker = create_landmarker()

    try:
        while cap.isOpened() and frame_idx < max_frames:
            ret, frame = cap.read()
            if not ret:
                break

            # Podgląd co 10. klatkę
            if frame_idx % 10 == 0:
                h, w = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
                result = landmarker.detect_for_video(mp_image, int(frame_idx / fps * 1000))

                if result.pose_landmarks:
                    lm = result.pose_landmarks[0]
                    frame = draw_pose_on_frame(frame, lm, rules, w, h)
                    ok, buf = cv2.imencode(".jpg", frame)
                    if ok:
                        annotated.append((frame_idx, buf.tobytes()))

            frame_idx += 1
    finally:
        cap.release()
        landmarker.close()

    return annotated
