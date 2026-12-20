"""
Analiza wideo (MediaPipe Pose) pod kątem parametrów biomechanicznych
protokołu FMS Quick Screen – test „Przysiad” (Deep Squat).

Moduł rozszerza pierwotny analizator o parametry wskazane w pliku
„Kryteria oceny przysiadu.pdf”:

  * Płaszczyzna strzałkowa (widok z boku):
      - głębokość przysiadu (nachylenie kości udowej)
      - zgięcie w stawie kolanowym i biodrowym
      - zgięcie grzbietowe stawu skokowego (pochylenie piszczeli)
      - nachylenie tułowia + różnica tułów/piszczel (równoległość)
      - zgięcie w stawie ramiennym i kąt w łokciu
      - kontrola miednicy (równoległość tułowia i uda)

  * Płaszczyzna czołowa (widok z przodu):
      - FPPA (kąt koślawości kolana)
      - poziomowanie obręczy barkowej/kijka
      - poziomowanie miednicy
      - przesunięcie boczne tułowia (hip shift)

Dodatkowo moduł:
  - zlicza powtórzenia przysiadu na podstawie cyklu zgięcia kolana,
  - wskazuje najniższą pozycję przysiadu (klatkę o największej głębokości),
  - generuje podgląd klatek z „patyczakiem” wyłącznie dla najniższych pozycji,
  - tworzy strukturę JSON z wynikami z obu filmów (do zapisu i oceny LLM).
"""

import math
import os
from dataclasses import dataclass, field
from typing import Optional

import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

# === KONFIGURACJA ===

MODEL_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "models",
    "pose_landmarker_lite.task",
)

# Indeksy landmarków MediaPipe Pose
NOSE = 0
LEFT_SHOULDER, RIGHT_SHOULDER = 11, 12
LEFT_ELBOW, RIGHT_ELBOW = 13, 14
LEFT_WRIST, RIGHT_WRIST = 15, 16
LEFT_HIP, RIGHT_HIP = 23, 24
LEFT_KNEE, RIGHT_KNEE = 25, 26
LEFT_ANKLE, RIGHT_ANKLE = 27, 28
LEFT_HEEL, RIGHT_HEEL = 29, 30
LEFT_FOOT_INDEX, RIGHT_FOOT_INDEX = 31, 32

# Połączenia dla rysowania „patyczaka”
POSE_CONNECTIONS = [
    (LEFT_SHOULDER, RIGHT_SHOULDER),
    (LEFT_SHOULDER, LEFT_HIP),
    (RIGHT_SHOULDER, RIGHT_HIP),
    (LEFT_HIP, RIGHT_HIP),
    (LEFT_SHOULDER, LEFT_ELBOW), (LEFT_ELBOW, LEFT_WRIST),
    (RIGHT_SHOULDER, RIGHT_ELBOW), (RIGHT_ELBOW, RIGHT_WRIST),
    (LEFT_HIP, LEFT_KNEE), (LEFT_KNEE, LEFT_ANKLE),
    (RIGHT_HIP, RIGHT_KNEE), (RIGHT_KNEE, RIGHT_ANKLE),
    (LEFT_ANKLE, LEFT_HEEL), (RIGHT_ANKLE, RIGHT_HEEL),
    (LEFT_HEEL, LEFT_FOOT_INDEX), (RIGHT_HEEL, RIGHT_FOOT_INDEX),
    (NOSE, LEFT_SHOULDER), (NOSE, RIGHT_SHOULDER),
]

SIDE_JOINTS = {
    "left": {
        "shoulder": LEFT_SHOULDER, "elbow": LEFT_ELBOW, "wrist": LEFT_WRIST,
        "hip": LEFT_HIP, "knee": LEFT_KNEE, "ankle": LEFT_ANKLE,
        "heel": LEFT_HEEL, "foot": LEFT_FOOT_INDEX,
    },
    "right": {
        "shoulder": RIGHT_SHOULDER, "elbow": RIGHT_ELBOW, "wrist": RIGHT_WRIST,
        "hip": RIGHT_HIP, "knee": RIGHT_KNEE, "ankle": RIGHT_ANKLE,
        "heel": RIGHT_HEEL, "foot": RIGHT_FOOT_INDEX,
    },
}


# === STRUKTURY DANYCH ===

@dataclass
class FrameAnalysis:
    """Wynik analizy pojedynczej klatki."""
    frame_index: int
    timestamp: float
    lowest: bool = False                      # czy to najniższa pozycja przysiadu
    rep_number: Optional[int] = None          # numer powtórzenia (0-based)
    angles: dict = field(default_factory=dict)  # parametr -> wartość (stopnie)


@dataclass
class VideoAnalysisResult:
    """Zbiorczy wynik analizy jednego filmu (jednej płaszczyzny)."""
    plane: str                       # "sagittal" | "frontal"
    side: Optional[str]              # dla sagittal: strona bliżej kamery
    rep_count: int
    lowest_frames: list              # FrameAnalysis dla najniższych pozycji
    avg_parameters: dict             # parametr -> średnia z najniższych pozycji
    min_parameters: dict             # parametr -> wartość ekstremalna
    analyzed_frames: int
    total_frames: int
    detection_ok: bool


# === FUNKCJE POMOCNICZE ===

def calculate_angle(a, b, c):
    """Kąt ABC (stopnie) między punktami a-b-c (b = wierzchołek). 2D/3D."""
    a = np.array(a, dtype=np.float64)
    b = np.array(b, dtype=np.float64)
    c = np.array(c, dtype=np.float64)
    ba = a - b
    bc = c - b
    nba = np.linalg.norm(ba)
    nbc = np.linalg.norm(bc)
    if nba == 0 or nbc == 0:
        return 0.0
    cos = np.dot(ba, bc) / (nba * nbc)
    return float(np.degrees(np.arccos(np.clip(cos, -1.0, 1.0))))


def angle_from_vertical(a, b):
    """
    Odchylenie odcinka a->b od osi pionowej (2D, x-y). Zwraca kąt 0..90°,
    niezależnie od kierunku (segment skierowany w górę lub w dół daje 0°,
    gdy jest dokładnie pionowy).
    """
    v = np.array(b, dtype=np.float64) - np.array(a, dtype=np.float64)
    norm = np.linalg.norm(v)
    if norm == 0:
        return 0.0
    vertical = np.array([0.0, 1.0])
    cos = np.dot(v / norm, vertical)
    ang = float(np.degrees(np.arccos(np.clip(cos, -1.0, 1.0))))
    # odchylenie od osi (nie od skierowanego wektora) -> zakres 0..90
    return min(ang, 180.0 - ang)


def angle_from_horizontal(a, b):
    """Odchylenie odcinka a->b od osi poziomej (2D, x-y). 0 = poziomo, 0..90°."""
    v = np.array(b, dtype=np.float64) - np.array(a, dtype=np.float64)
    norm = np.linalg.norm(v)
    if norm == 0:
        return 0.0
    horizontal = np.array([1.0, 0.0])
    cos = np.dot(v / norm, horizontal)
    ang = float(np.degrees(np.arccos(np.clip(cos, -1.0, 1.0))))
    return min(ang, 180.0 - ang)


def get_coords(lm, joint_id, w, h):
    """Współrzędne punktu przeliczone do pikseli (x, y)."""
    p = lm[joint_id]
    return (p.x * w, p.y * h)


def create_landmarker():
    """Tworzy PoseLandmarker (tryb VIDEO)."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Brak pliku modelu: {MODEL_PATH}\n"
            "Pobierz pose_landmarker_lite.task i umieść go w models/."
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


# === OBLICZANIE PARAMETRÓW ===

def compute_sagittal_parameters(lm, w, h, side_key):
    """Parametry biomechaniczne w płaszczyźnie strzałkowej (widok z boku)."""
    s = SIDE_JOINTS[side_key]
    sh = get_coords(lm, s["shoulder"], w, h)
    hip = get_coords(lm, s["hip"], w, h)
    knee = get_coords(lm, s["knee"], w, h)
    ankle = get_coords(lm, s["ankle"], w, h)
    elbow = get_coords(lm, s["elbow"], w, h)
    wrist = get_coords(lm, s["wrist"], w, h)

    # --- Głębokość przysiadu: nachylenie kości udowej (hip->knee) od poziomu.
    # Wartość ujemna = biodro poniżej kolana.
    thigh_angle = angle_from_horizontal(hip, knee)
    thigh_angle = -thigh_angle if hip[1] > knee[1] else thigh_angle
    # (gdy hip.y > knee.y, biodro jest niżej = nachylenie ujemne)

    # --- Zgięcie kolana: kąt hip-knee-ankle (kąt zewnętrzny ~115-135 st.)
    knee_flexion = calculate_angle(hip, knee, ankle)

    # --- Zgięcie biodra: kąt shoulder-hip-knee (110-130)
    hip_flexion = calculate_angle(sh, hip, knee)

    # --- Zgięcie grzbietowe skokowe / pochylenie piszczeli (knee->ankle) od pionu
    ankle_dorsiflexion = angle_from_vertical(knee, ankle)

    # --- Nachylenie tułowia (hip->shoulder) od pionu
    trunk_inclination = angle_from_vertical(hip, sh)

    # --- Równoległość tułowia i piszczeli: różnica nachyleń od pionu
    tibia_trunk_diff = abs(ankle_dorsiflexion - trunk_inclination)

    # --- Zgięcie ramienne: kąt między tułowiem (hip->shoulder) a ramieniem
    #     (shoulder->elbow): 180 - kąt między wektorami tułowia i ramienia.
    v_trunk = np.array(sh) - np.array(hip)
    v_arm = np.array(elbow) - np.array(sh)
    n1 = np.linalg.norm(v_trunk)
    n2 = np.linalg.norm(v_arm)
    if n1 and n2:
        cos = np.dot(v_trunk / n1, v_arm / n2)
        inner_angle = np.degrees(np.arccos(np.clip(cos, -1.0, 1.0)))
        shoulder_flexion = 180.0 - inner_angle
    else:
        shoulder_flexion = 0.0

    # --- Kąt w łokciu (full extension)
    elbow_angle = calculate_angle(sh, elbow, wrist)

    # --- Kontrola miednicy: równoległość tułowia i kości udowej
    #     (kąt między wektorami hip->shoulder a knee->hip)
    v_thigh = np.array(hip) - np.array(knee)
    n3 = np.linalg.norm(v_thigh)
    if n1 and n3:
        cos = np.dot(v_trunk / n1, v_thigh / n3)
        trunk_thigh = float(np.degrees(np.arccos(np.clip(cos, -1.0, 1.0))))
    else:
        trunk_thigh = 0.0

    return {
        "squat_depth_deg": round(thigh_angle, 1),
        "knee_flexion_deg": round(knee_flexion, 1),
        "hip_flexion_deg": round(hip_flexion, 1),
        "ankle_dorsiflexion_deg": round(ankle_dorsiflexion, 1),
        "trunk_inclination_deg": round(trunk_inclination, 1),
        "tibia_trunk_diff_deg": round(tibia_trunk_diff, 1),
        "shoulder_flexion_deg": round(shoulder_flexion, 1),
        "elbow_angle_deg": round(elbow_angle, 1),
        "trunk_thigh_parallel_deg": round(trunk_thigh, 1),
    }


def compute_frontal_parameters(lm, w, h):
    """Parametry biomechaniczne w płaszczyźnie czołowej (widok z przodu)."""
    lsh = get_coords(lm, LEFT_SHOULDER, w, h)
    rsh = get_coords(lm, RIGHT_SHOULDER, w, h)
    lhip = get_coords(lm, LEFT_HIP, w, h)
    rhip = get_coords(lm, RIGHT_HIP, w, h)
    lknee = get_coords(lm, LEFT_KNEE, w, h)
    rknee = get_coords(lm, RIGHT_KNEE, w, h)
    lank = get_coords(lm, LEFT_ANKLE, w, h)
    rank = get_coords(lm, RIGHT_ANKLE, w, h)

    # --- FPPA: kąt koślawości kolana w rzucie na płaszczyznę czołową.
    # Mierzymy rozbieżność kierunku podudzia (knee->ankle) od kierunku uda
    # (hip->knee) w projekcji czołowej (x, y). Wartość ~0-5° = kolano w linii,
    # większe wartości = koślawienie (valgus collapse).
    def fppa(hip, knee, ankle):
        v_thigh = np.array([knee[0] - hip[0], knee[1] - hip[1]])
        v_shank = np.array([ankle[0] - knee[0], ankle[1] - knee[1]])
        n1 = np.linalg.norm(v_thigh)
        n2 = np.linalg.norm(v_shank)
        if n1 == 0 or n2 == 0:
            return 0.0
        cross = abs(v_thigh[0] * v_shank[1] - v_thigh[1] * v_shank[0]) / (n1 * n2)
        return float(np.degrees(np.arcsin(np.clip(cross, -1.0, 1.0))))

    fppa_left = fppa(lhip, lknee, lank)
    fppa_right = fppa(rhip, rknee, rank)

    # --- Poziomowanie obręczy barkowej (kijka): kąt linii barków od poziomu
    shoulder_leveling = angle_from_horizontal(lsh, rsh)
    # Normalizacja: wartość 0 = poziomo. angle_from_horizontal zwraca 0..90
    shoulder_leveling = min(shoulder_leveling, 180 - shoulder_leveling)

    # --- Poziomowanie miednicy: kąt linii ASIS (bioder) od poziomu
    pelvis_leveling = angle_from_horizontal(lhip, rhip)
    pelvis_leveling = min(pelvis_leveling, 180 - pelvis_leveling)

    # --- Hip shift: odchylenie linii (środek miednicy -> środek mostka) od pionu
    mid_hip = ((lhip[0] + rhip[0]) / 2, (lhip[1] + rhip[1]) / 2)
    mid_sh = ((lsh[0] + rsh[0]) / 2, (lsh[1] + rsh[1]) / 2)
    hip_shift = angle_from_vertical(mid_hip, mid_sh)

    return {
        "fppa_deg": round((fppa_left + fppa_right) / 2, 1),
        "fppa_left_deg": round(fppa_left, 1),
        "fppa_right_deg": round(fppa_right, 1),
        "shoulder_leveling_deg": round(shoulder_leveling, 1),
        "pelvis_leveling_deg": round(pelvis_leveling, 1),
        "hip_shift_deg": round(hip_shift, 1),
    }


# === GŁÓWNA ANALIZA POJEDYNCZEGO FILMU ===

def analyze_video(
    video_path: str,
    plane: str,
    side: Optional[str] = None,
    max_frames: int = None,
) -> VideoAnalysisResult:
    """
    Analizuje pojedynczy film w wybranej płaszczyźnie.

    plane: "sagittal" | "frontal"
    side : dla sagittal – "left" | "right" (strona ciała bliżej kamery)
    """
    plane = plane.lower()
    if plane not in ("sagittal", "frontal"):
        raise ValueError("plane musi być 'sagittal' lub 'frontal'")
    if plane == "sagittal":
        if side not in ("left", "right"):
            raise ValueError("Dla płaszczyzny strzałkowej wymagana jest strona "
                             "('left'/'right') bliżej kamery.")
        side_key = side
    else:
        side_key = None

    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    if fps <= 0:
        fps = 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if max_frames is None:
        max_frames = total_frames or 300

    landmarker = create_landmarker()
    frames_data = []   # list of dicts: frame_index, params, depth_score

    try:
        frame_idx = 0
        while cap.isOpened() and frame_idx < max_frames:
            ret, frame = cap.read()
            if not ret:
                break

            # analizujemy co 3. klatkę (wydajność)
            if frame_idx % 3 != 0:
                frame_idx += 1
                continue

            h, w = frame.shape[:2]
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=np.ascontiguousarray(rgb),
            )
            result = landmarker.detect_for_video(
                mp_image, int(frame_idx / fps * 1000)
            )

            if result.pose_landmarks:
                lm = result.pose_landmarks[0]
                if plane == "sagittal":
                    params = compute_sagittal_parameters(lm, w, h, side_key)
                    depth = params["squat_depth_deg"]
                else:
                    params = compute_frontal_parameters(lm, w, h)
                    # na widoku czołowym najniższą pozycję wyznaczamy przez
                    # pionowe położenie biodra (im większe y, tym niżej)
                    hip = get_coords(lm, LEFT_HIP, w, h)
                    depth = hip[1]
                frames_data.append({
                    "frame_index": frame_idx,
                    "timestamp": frame_idx / fps,
                    "params": params,
                    "depth": depth,
                })

            frame_idx += 1
    finally:
        cap.release()
        landmarker.close()

    analyzed = len(frames_data)
    if analyzed == 0:
        return VideoAnalysisResult(
            plane=plane, side=side, rep_count=0, lowest_frames=[],
            avg_parameters={}, min_parameters={}, analyzed_frames=0,
            total_frames=total_frames, detection_ok=False,
        )

    # --- Zliczanie powtórzeń (na podstawie cyklu głębokości) ---
    rep_count = estimate_reps([d["depth"] for d in frames_data], plane)
    # --- Wykrywanie najniższych pozycji przysiadu ---
    depths = [d["depth"] for d in frames_data]
    if plane == "sagittal":
        # najgłębszy przysiad = minimalna wartość (najbardziej ujemne nachylenie)
        lowest_threshold = np.percentile(depths, 15)
        lowest_idx = [i for i, d in enumerate(frames_data)
                      if d["depth"] <= lowest_threshold]
    else:
        # najniższa pozycja = biodro najniżej (maksymalne y)
        highest_y = np.percentile(depths, 85)
        lowest_idx = [i for i, d in enumerate(frames_data)
                      if d["depth"] >= highest_y]

    # wybieramy spójny podzbiór (co najmniej jeden), ograniczony do ~6 klatek
    lowest_idx = lowest_idx or [int(np.argmin(depths))]
    if len(lowest_idx) > 8:
        step = len(lowest_idx) // 8 or 1
        lowest_idx = lowest_idx[::step][:8]

    lowest_frames = []
    for i in lowest_idx:
        fa = FrameAnalysis(
            frame_index=frames_data[i]["frame_index"],
            timestamp=frames_data[i]["timestamp"],
            lowest=True,
            angles=frames_data[i]["params"],
        )
        lowest_frames.append(fa)

    # --- Agregacja parametrów z najniższych pozycji ---
    param_keys = list(lowest_frames[0].angles.keys())
    avg_parameters = {}
    min_parameters = {}
    for k in param_keys:
        vals = [fa.angles[k] for fa in lowest_frames if k in fa.angles]
        if vals:
            avg_parameters[k] = round(float(np.mean(vals)), 1)
            min_parameters[k] = round(min(vals), 1)

    return VideoAnalysisResult(
        plane=plane, side=side, rep_count=rep_count,
        lowest_frames=lowest_frames, avg_parameters=avg_parameters,
        min_parameters=min_parameters, analyzed_frames=analyzed,
        total_frames=total_frames, detection_ok=True,
    )


def estimate_reps(depth_series, plane):
    """
    Zlicza powtórzenia przysiadu na podstawie cykli zmiany głębokości.
    Dla płaszczyzny strzałkowej „głęboko” = bardziej ujemne nachylenie uda,
    dla czołowej „głęboko” = biodro niżej (większe y).
    """
    if len(depth_series) < 6:
        return 0
    values = np.asarray(depth_series, dtype=np.float64)
    smoothed = np.convolve(values, np.ones(3) / 3, mode="valid") if len(values) >= 3 else values
    low = float(np.percentile(smoothed, 20))
    high = float(np.percentile(smoothed, 80))
    if high - low < 1e-6:
        return 0
    threshold = (low + high) / 2
    if plane == "frontal":
        # głęboko = biodro poniżej progu (większe y)
        deep = smoothed > threshold
    else:
        # strzałkowa: głęboko = bardziej ujemne nachylenie (poniżej progu)
        deep = smoothed < threshold
    reps = 0
    for i in range(1, len(deep)):
        if deep[i - 1] and not deep[i]:
            reps += 1
    return max(reps, 1)


# === RYSOWANIE I PODGLĄD KLATEK ===

def draw_pose_on_frame(frame, screen_landmarks, params_text, params_color=None):
    """Rysuje „patyczak” (szkielet) na klatce i nanosi parametry."""
    h, w = frame.shape[:2]
    points = [(int(lm.x * w), int(lm.y * h)) for lm in screen_landmarks]

    for start, end in POSE_CONNECTIONS:
        cv2.line(frame, points[start], points[end], (0, 255, 255), 2)
    for pt in points:
        cv2.circle(frame, pt, 3, (255, 255, 255), -1)
        cv2.circle(frame, pt, 3, (0, 200, 255), 1)

    y_offset = 25
    for label, value in params_text:
        color = params_color.get(label, (255, 255, 255)) if params_color else (255, 255, 255)
        cv2.putText(
            frame, f"{label}: {value}", (10, y_offset),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1, cv2.LINE_AA,
        )
        y_offset += 20
    return frame


def generate_lowest_frames(
    video_path: str,
    plane: str,
    side: Optional[str] = None,
    max_frames: int = None,
    max_output: int = 4,
):
    """
    Generuje klatki z wizualizacją „patyczaka” wyłącznie dla najniższej
    pozycji przysiadu. Zwraca listę (frame_index, jpeg_bytes).
    """
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    if fps <= 0:
        fps = 30.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if max_frames is None:
        max_frames = total_frames or 300

    landmarker = create_landmarker()
    frame_depths = []   # (frame_index, depth)
    frame_data = []     # (frame_index, frame_bgr, params, landmarks)

    try:
        frame_idx = 0
        while cap.isOpened() and frame_idx < max_frames:
            ret, frame = cap.read()
            if not ret:
                break
            if frame_idx % 3 != 0:
                frame_idx += 1
                continue

            h, w = frame.shape[:2]
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=np.ascontiguousarray(rgb),
            )
            result = landmarker.detect_for_video(
                mp_image, int(frame_idx / fps * 1000)
            )
            if result.pose_landmarks:
                lm = result.pose_landmarks[0]
                if plane == "sagittal":
                    params = compute_sagittal_parameters(lm, w, h, side)
                    depth = params["squat_depth_deg"]
                else:
                    params = compute_frontal_parameters(lm, w, h)
                    hip = get_coords(lm, LEFT_HIP, w, h)
                    depth = hip[1]
                frame_depths.append((frame_idx, depth))
                frame_data.append((frame_idx, frame.copy(), params, result.pose_landmarks[0]))
            frame_idx += 1
    finally:
        cap.release()
        landmarker.close()

    if not frame_data:
        return []

    depths = [d for _, d in frame_depths]
    if plane == "sagittal":
        threshold = np.percentile(depths, 15)
        chosen = [i for i, (_, d) in enumerate(frame_depths) if d <= threshold]
    else:
        threshold = np.percentile(depths, 85)
        chosen = [i for i, (_, d) in enumerate(frame_depths) if d >= threshold]

    chosen = chosen or [int(np.argmin(depths if plane == "sagittal" else [-x for x in depths]))]
    if len(chosen) > max_output:
        step = len(chosen) // max_output or 1
        chosen = chosen[::step][:max_output]

    output = []
    for ci in chosen:
        fidx, frame, params, lm = frame_data[ci]
        # zbuduj tekst parametrów
        params_text = [(k, f"{v}°") for k, v in params.items()]
        frame = draw_pose_on_frame(frame, lm, params_text)
        ok, buf = cv2.imencode(".jpg", frame)
        if ok:
            output.append((fidx, buf.tobytes()))
    return output


# === BUDOWANIE JSON Z WYNIKÓW ===

def build_results_json(
    sagittal_result: VideoAnalysisResult,
    frontal_result: VideoAnalysisResult,
    metadata: dict,
):
    """
    Tworzy strukturę (słownik, możliwy do zapisu jako JSON) zawierającą
    wyniki obu filmów oraz metadane (podkładka, ból, strona bliżej kamery).
    """
    payload = {
        "exercise": "przysiad",
        "metadata": metadata,
        "rep_count": {
            "sagittal": sagittal_result.rep_count,
            "frontal": frontal_result.rep_count,
        },
        "planes": {
            "sagittal": {
                "side": sagittal_result.side,
                "detected": sagittal_result.detection_ok,
                "analyzed_frames": sagittal_result.analyzed_frames,
                "rep_count": sagittal_result.rep_count,
                "parameters_lowest": sagittal_result.avg_parameters,
            },
            "frontal": {
                "detected": frontal_result.detection_ok,
                "analyzed_frames": frontal_result.analyzed_frames,
                "rep_count": frontal_result.rep_count,
                "parameters_lowest": frontal_result.avg_parameters,
            },
        },
    }
    return payload
