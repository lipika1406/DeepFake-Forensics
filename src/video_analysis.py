
import cv2
import os
import tempfile

from src.detector import analyze_image

def analyze_video(video_path, max_frames=8):
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError("Could not open video file.")

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if total_frames <= 0:
        cap.release()
        raise ValueError("Video contains no readable frames.")

    frame_indices = list(
        range(0, total_frames, max(1, total_frames // max_frames))
    )[:max_frames]

    results = []

    try:
        for frame_number in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            success, frame = cap.read()

            if not success:
                continue

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            from PIL import Image
            image = Image.fromarray(frame_rgb)

            prediction = analyze_image(image)

            results.append({
                "frame": frame_number,
                "prediction": prediction["prediction"],
                "confidence": prediction["confidence"]
            })

    finally:
        cap.release()

    return results
