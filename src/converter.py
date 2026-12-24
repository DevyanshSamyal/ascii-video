import cv2
import numpy as np
import json
from pathlib import Path

# ---------- SETTINGS ----------
VIDEO = "cat.mp4"
OUTPUT = "static/frames.json"

COLS = 110
INTRO = 5.0
RAMP = " .:-=+*#%@"
HIDE_BLACKOUTS = True
# ------------------------------


def find_box(path):
    cap = cv2.VideoCapture(path)

    if not cap.isOpened():
        raise FileNotFoundError(f"Could not open video: {path}")

    y0 = x0 = 10**9
    y1 = x1 = 0
    n = 0

    while True:
        ok, frame = cap.read()

        if not ok:
            break

        if n % 20 == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            ys, xs = np.where(gray > 12)

            if len(ys):
                y0 = min(y0, ys.min())
                y1 = max(y1, ys.max())
                x0 = min(x0, xs.min())
                x1 = max(x1, xs.max())

        n += 1

    cap.release()

    if y0 == 10**9:
        raise ValueError("Could not detect any visible content in the video.")

    return y0, y1 + 1, x0, x1 + 1


def load_frames(path):
    y0, y1, x0, x1 = find_box(path)

    rows = max(1, int(COLS * (y1 - y0) / (x1 - x0) * 0.5))

    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS)

    if not fps or fps <= 0:
        fps = 30

    raw = []
    bright = []

    while True:
        ok, frame = cap.read()

        if not ok:
            break

        gray = cv2.cvtColor(
            frame[y0:y1, x0:x1],
            cv2.COLOR_BGR2GRAY
        )

        bright.append(gray.mean())

        small = cv2.resize(
            gray,
            (COLS, rows),
            interpolation=cv2.INTER_AREA
        )

        raw.append(small.astype(np.float32))

    cap.release()

    if not raw:
        raise ValueError("No frames could be extracted from the video.")

    # Identify dark frames
    dark = np.array(bright) < np.median(bright) * 0.4

    # Collect pixel values from non-dark frames
    good = [r for r, is_dark in zip(raw, dark) if not is_dark]

    if not good:
        raise ValueError("All video frames appear to be dark.")

    # Fixed contrast range for the entire video
    good = np.concatenate([r.flatten() for r in good])

    lo, hi = np.percentile(good, 2), np.percentile(good, 98)

    frames = []
    last = None

    for gray, is_dark in zip(raw, dark):

        if HIDE_BLACKOUTS and is_dark and last is not None:
            frames.append(last)
            continue

        gray = np.clip(
            (gray - lo) / max(hi - lo, 1),
            0,
            1
        )

        indexes = (gray * (len(RAMP) - 1)).astype(int)

        # Convert numeric indexes into ASCII characters
        ascii_rows = [
            "".join(RAMP[index] for index in row)
            for row in indexes
        ]

        last = "\n".join(ascii_rows)
        frames.append(last)

    return frames, fps, rows


def main():
    project_root = Path(__file__).resolve().parent.parent

    video_path = project_root / VIDEO
    output_path = project_root / OUTPUT

    print("Starting video conversion...")

    frames, fps, rows = load_frames(str(video_path))

    # Create output directory if it doesn't exist
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Prepare JSON data
    data = {
        "fps": fps,
        "cols": COLS,
        "rows": rows,
        "intro": INTRO,
        "ramp": RAMP,
        "frames": frames
    }

    # Write JSON file
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, separators=(",", ":"))

    print("Conversion completed!")
    print(f"Video: {video_path.name}")
    print(f"Frames generated: {len(frames)}")
    print(f"Resolution: {COLS} x {rows}")
    print(f"FPS: {fps:.2f}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()