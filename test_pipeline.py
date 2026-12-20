"""Test end-to-end: syntetyczne wideo + analiza przez analyzer.py."""
import numpy as np
import cv2

import analyzer

FPS = 30
FRAMES = 120
W, H = 640, 480


def make_test_video(path):
    """Generuje proste wideo z animowanym 'przysiadem' (kreski zamiast człowieka).

    Uwaga: tak syntetyczne wideo najpewniej NIE zostanie wykryte przez
    MediaPipe (model jest uczony na prawdziwych sylwetkach). Test sprawdza
    przede wszystkim, czy pipeline (odczyt klatek, detekcja, brak wyjątków)
    działa poprawnie i czy wynik ma sensowną strukturę.
    """
    out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for i in range(FRAMES):
        img = np.full((H, W, 3), (40, 40, 40), dtype=np.uint8)
        t = i / FRAMES
        squat = (1 - np.cos(2 * np.pi * 2 * t)) / 2  # 2 pełne cykle

        shoulder = (W // 2, int(150 - squat * 10))
        hip = (W // 2, int(230 + squat * 100))
        knee = (W // 2 + int(40 * (1 - squat)), int(330 + squat * 20))
        ankle = (W // 2, 430)

        cv2.line(img, shoulder, hip, (255, 255, 255), 10)
        cv2.line(img, hip, knee, (255, 255, 255), 10)
        cv2.line(img, knee, ankle, (255, 255, 255), 10)
        out.write(img)
    out.release()


def main():
    video_path = "/tmp/test_squat.mp4"
    make_test_video(video_path)
    print(f"Wideo testowe: {video_path} ({os.path.getsize(video_path)} B)")

    result = analyzer.analyze_video(video_path, "przysiad")
    print("--- WYNIK ANALIZY ---")
    print("Ćwiczenie:", result.exercise_key)
    print("Klatki łącznie:", result.total_frames)
    print("Klatki z wykrytą sylwetką:", result.analyzed_frames)
    print("Szac. powtórzenia:", result.rep_count)
    print("Ocena ogólna:", result.overall_score)
    print("Średnie kąty:", {k: round(v, 1) for k, v in result.avg_angles.items()})
    print("Problemy:", result.issues_counter)
    print("Rekomendacje:")
    for rec in result.recommendations:
        print("  -", rec.splitlines()[0])

    annotated = analyzer.generate_annotated_frames(video_path, "przysiad", max_frames=60)
    print("Klatki z zaznaczonym szkieletem:", len(annotated))
    print("TEST PIPELINE: OK")


if __name__ == "__main__":
    import os
    main()
