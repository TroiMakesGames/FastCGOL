
import csv
import ast
import re
import bisect
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import shutil

# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).parent

CSV_FILE = BASE_DIR / "csv_periter.csv"
RECORDINGS_DIR = BASE_DIR / "Recordings"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_FILE = OUTPUT_DIR / "comparison.mp4"

FFMPEG_PATH = shutil.which("ffmpeg")

if FFMPEG_PATH is None:
    FFMPEG_PATH = r"C:\Users\Admin\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe "

FPS = 60
MAX_DURATION = 600 - 1.5  # seconds
TOTAL_GENERATIONS = 10000

VIDEO_WIDTH = 480 * 4
VIDEO_HEIGHT = 480 * 4

GRID_COLUMNS = 4
GRID_ROWS = 4

TILE_WIDTH = VIDEO_WIDTH // GRID_COLUMNS
TILE_HEIGHT = VIDEO_HEIGHT // GRID_ROWS

# Video encoding
VIDEO_CRF = 16
VIDEO_PRESET = "slow"

# Display labels above each simulation
SHOW_LABELS = True
LABEL_HEIGHT = 32
LABEL_FONT_SIZE = 19

# Completion indicator
SHOW_COMPLETION_TINT = True
COMPLETION_TINT_STRENGTH = 0.18

# Progress bars
SHOW_PROGRESS_BARS = True
PROGRESS_BAR_HEIGHT = 7
PROGRESS_BAR_COLOR = (50, 210, 100)
PROGRESS_BAR_BACKGROUND = (65, 65, 65)

START_DELAY = 1.5   # seconds

# Select the six implementations here.
#
# Each entry must match one CSV row.
# "language" corresponds to column 1.
# "logic" corresponds to column 2.
# "software" corresponds to column 3.
# "size" corresponds to column 4.


SELECTED = [

    {
        "language": "cs",
        "logic": "cgol",
        "software": "shader",
        "size": 1600,
        "label": "C# OpenTK - cgol shader",
        "label_color": (142, 0, 152),
    },

    {
        "language": "cs",
        "logic": "licgol",
        "software": "flagged",
        "size": 1600,
        "label": "C# OpenTK - licgol flagged",
        "label_color": (142, 0, 152),
    },

    {
        "language": "cs",
        "logic": "licgol",
        "software": "None",
        "size": 1600,
        "label": "C# OpenTK - licgol",
        "label_color": (142, 0, 152),
    },

    {
        "language": "cs",
        "logic": "cgol",
        "software": "None",
        "size": 1600,
        "label": "C# OpenTK - cgol",
        "label_color": (142, 0, 152),
    },

    {
        "language": "cr",
        "logic": "licgol",
        "software": "flagged",
        "size": 1600,
        "label": "C++ Raylib - licgol flagged",
        "label_color": (0, 0, 170),
    },

    {
        "language": "cr",
        "logic": "licgol",
        "software": "multithreaded",
        "size": 1600,
        "label": "C++ Raylib - licgol multi.",
        "label_color": (0, 0, 170),
    },

    {
        "language": "cr",
        "logic": "licgol",
        "software": "None",
        "size": 1600,
        "label": "C++ Raylib - licgol",
        "label_color": (0, 0, 170),
    },

    {
        "language": "cr",
        "logic": "licgol",
        "software": "atomic",
        "size": 1600,
        "label": "C++ Raylib - licgol atomic",
        "label_color": (0, 0, 170),
    },

    {
        "language": "js",
        "logic": "licgol",
        "software": "flagged",
        "size": 1600,
        "label": "JavaScript Chrome - licgol flagged",
        "label_color": (40, 140, 0),
    },

    {
        "language": "js",
        "logic": "licgol",
        "software": "None",
        "size": 1600,
        "label": "JavaScript Chrome - licgol",
        "label_color": (40, 140, 0),
    },

    {
        "language": "js",
        "logic": "cgol",
        "software": "None",
        "size": 1600,
        "label": "JavaScript Chrome - cgol",
        "label_color": (40, 140, 0),
    },

    {
        "language": "pp",
        "logic": "licgol",
        "software": "None",
        "size": 1600,
        "label": "Python Pygame - licgol",
        "label_color": (200, 40, 0),
    },

    {
        "language": "pp",
        "logic": "licgol",
        "software": "flagged",
        "size": 1600,
        "label": "Python Pygame - licgol flagged",
        "label_color": (200, 40, 0),
    },

    {
        "language": "cr",
        "logic": "cgol",
        "software": "None",
        "size": 1600,
        "label": "C++ Raylib - cgol",
        "label_color": (0, 0, 170),
    },

    {
        "language": "pp",
        "logic": "icgol",
        "software": "None",
        "size": 1600,
        "label": "Python Pygame - icgol",
        "label_color": (200, 40, 0),
    },

    {
        "language": "pp",
        "logic": "cgol",
        "software": "None",
        "size": 1600,
        "label": "Python Pygame - cgol",
        "label_color": (200, 40, 0),
    }
]

"""SELECTED = [

    {
        "language": "cs",
        "logic": "cgol",
        "software": "shader",
        "size": 400,
        "label": "C# OpenTK - cgol shader",
        "label_color": (142, 0, 152),
    },

    {
        "language": "cs",
        "logic": "licgol",
        "software": "flagged",
        "size": 400,
        "label": "C# OpenTK - licgol flagged",
        "label_color": (142, 0, 152),
    },

    {
        "language": "cs",
        "logic": "licgol",
        "software": "None",
        "size": 400,
        "label": "C# OpenTK - licgol",
        "label_color": (142, 0, 152),
    },

    {
        "language": "cs",
        "logic": "cgol",
        "software": "None",
        "size": 400,
        "label": "C# OpenTK - cgol",
        "label_color": (142, 0, 152),
    },
]"""

"""SELECTED = [
    {
        "language": "js",
        "logic": "licgol",
        "software": "None",
        "size": 400,
        "label": "JavaScript Chrome - licgol",
        "label_color": (40, 140, 0),
    },

    {
        "language": "js",
        "logic": "cgol",
        "software": "None",
        "size": 400,
        "label": "JavaScript Chrome - cgol",
        "label_color": (40, 140, 0),
    }
]"""

"""SELECTED = [
    {
        "language": "pp",
        "logic": "licgol",
        "software": "None",
        "size": 400,
        "label": "Python Pygame - licgol",
        "label_color": (200, 40, 0),
    },

    {
        "language": "pp",
        "logic": "licgol",
        "software": "flagged",
        "size": 400,
        "label": "Python Pygame - licgol flagged",
        "label_color": (200, 40, 0),
    },

    {
        "language": "pp",
        "logic": "icgol",
        "software": "None",
        "size": 400,
        "label": "Python Pygame - icgol",
        "label_color": (200, 40, 0),
    },

    {
        "language": "pp",
        "logic": "cgol",
        "software": "None",
        "size": 400,
        "label": "Python Pygame - cgol",
        "label_color": (200, 40, 0),
    }
]"""

# ============================================================
# CSV LOADING
# ============================================================

def load_data():

    implementations = []

    with open(CSV_FILE, "r", newline="", encoding="utf-8-sig") as file:

        reader = csv.reader(file)

        for row_number, row in enumerate(reader, start=1):

            if not row:
                continue

            if len(row) < 6:
                raise ValueError(
                    f"Invalid CSV row {row_number}: {row}"
                )

            language = row[0].strip()
            logic = row[1].strip()
            software = row[2].strip()
            size = int(row[3])
            
            # Parse the timing list stored as a string.
            times = ast.literal_eval(row[-1])

            if not isinstance(times, list):
                raise ValueError(
                    f"Timing data on row {row_number} is not a list"
                )

            times = [float(t) for t in times[:TOTAL_GENERATIONS]]

            if any(t < 0 for t in times):
                raise ValueError(
                    f"Negative generation time on row {row_number}"
                )

            implementations.append({
                "language": language,
                "logic": logic,
                "software": software,
                "size": size,
                "times": times
            })

    return implementations


def select_implementations(data):

    selected = []

    for config in SELECTED:

        matches = [
            item for item in data

            if item["language"] == config["language"]
            and item["logic"] == config["logic"]
            and item["software"] == config["software"]
            and item["size"] == config["size"]
        ]

        if len(matches) != 1:
            raise ValueError(
                f"Expected exactly one CSV match for {config}, "
                f"found {len(matches)}"
            )

        item = matches[0].copy()
        item["label"] = config["label"]
        item["label_color"] = config["label_color"]

        # Calculate cumulative completion times.
        cumulative = []
        total = 0.0

        for duration in item["times"]:
            total += duration
            cumulative.append(total)

        item["timeline"] = cumulative

        selected.append(item)

    return selected


# ============================================================
# RECORDING LOADING
# ============================================================

def index_recordings(size):

    folder = RECORDINGS_DIR / str(size)

    if not folder.exists():
        raise FileNotFoundError(folder)

    recordings = {}

    pattern = re.compile(
        r"generation_(\d+)\.png",
        re.IGNORECASE
    )

    for path in folder.iterdir():

        match = pattern.fullmatch(path.name)

        if match:
            generation = int(match.group(1))
            recordings[generation] = path

    return recordings


def validate_recordings(selected):

    for item in selected:

        size = item["size"]
        recordings = index_recordings(size)

        required = TOTAL_GENERATIONS

        missing = [
            generation
            for generation in range(1, required + 1)
            if generation not in recordings
        ]

        if missing:
            raise FileNotFoundError(
                f"Missing {len(missing)} PNG files for size {size}. "
                f"First missing generations: {missing[:10]}"
            )

        item["recordings"] = recordings

        print(
            f"{item['label']}: "
            f"{required} generations available"
        )


# ============================================================
# IMAGE PROCESSING
# ============================================================

def load_simulation_image(path):

    with Image.open(path) as original:

        original = original.convert("RGB")

        # Resize to exactly fill the simulation tile.
        # Unlike thumbnail(), resize() also enlarges images.
        original = original.resize(
            (TILE_WIDTH, TILE_HEIGHT),
            Image.Resampling.LANCZOS
        )

        return original


def get_generation(item, video_time, first_frame=False):

    timeline = item["timeline"]

    if first_frame:
        return 1

    # Number of generations completed by this timestamp.
    completed = bisect.bisect_right(
        timeline,
        video_time * 1000
    )

    # Keep the display within available recordings.
    return max(
        1,
        min(completed, len(timeline))
    )

def apply_completion_tint(image):

    green_overlay = Image.new(
        "RGB",
        image.size,
        (0, 255, 80)
    )

    return Image.blend(
        image,
        green_overlay,
        COMPLETION_TINT_STRENGTH
    )


def compose_frame(selected, video_time, frame_number):

    canvas = Image.new(
        "RGB",
        (VIDEO_WIDTH, VIDEO_HEIGHT),
        (0, 0, 0)
    )

    draw = ImageDraw.Draw(canvas)

    try:
        font = ImageFont.truetype(
            r"C:\Windows\Fonts\arial.ttf",
            LABEL_FONT_SIZE
        )
    except OSError:
        font = ImageFont.load_default()

    for index, item in enumerate(selected):

        row = index // GRID_COLUMNS
        column = index % GRID_COLUMNS

        x = column * TILE_WIDTH
        y = row * TILE_HEIGHT

        simulation_time = max(0.0, video_time - START_DELAY)

        generation = get_generation(
            item,
            simulation_time,
            first_frame=(video_time < START_DELAY)
        )

        # Determine whether the simulation has finished.
        finished = generation >= TOTAL_GENERATIONS

        # Load image if generation changed.
        if item.get("cached_generation") != generation:

            path = item["recordings"][generation]

            item["cached_image"] = load_simulation_image(path)
            item["cached_generation"] = generation

        # Copy cached image so the original isn't modified.
        simulation_image = item["cached_image"].copy()

        # Apply green tint after completion.
        if finished and SHOW_COMPLETION_TINT:

            simulation_image = apply_completion_tint(
                simulation_image
            )

        canvas.paste(
            simulation_image,
            (x, y)
        )

        # ----------------------------------------------------
        # LABEL
        # ----------------------------------------------------

        if SHOW_LABELS:

            label = (
                f"{item['label']}  |  "
                f"Generation {generation:,}"
            )

            label_color = item['label_color']

            draw.rectangle(
                (x, y, x + TILE_WIDTH, y + LABEL_HEIGHT),
                fill=label_color
            )

            draw.text(
                (x + 12, y + 6),
                label,
                font=font,
                fill=(255, 255, 255)
            )

        # ----------------------------------------------------
        # PROGRESS BAR
        # ----------------------------------------------------

        if SHOW_PROGRESS_BARS:

            progress = min(
                generation / TOTAL_GENERATIONS,
                1.0
            )

            bar_x = x + 12
            bar_y = y + TILE_HEIGHT - PROGRESS_BAR_HEIGHT - 12

            bar_width = TILE_WIDTH - 24

            filled_width = int(
                bar_width * progress
            )

            # Background.
            draw.rectangle(
                (
                    bar_x,
                    bar_y,
                    bar_x + bar_width,
                    bar_y + PROGRESS_BAR_HEIGHT
                ),
                fill=PROGRESS_BAR_BACKGROUND
            )

            # Filled portion.
            if filled_width > 0:

                draw.rectangle(
                    (
                        bar_x,
                        bar_y,
                        bar_x + filled_width,
                        bar_y + PROGRESS_BAR_HEIGHT
                    ),
                    fill=PROGRESS_BAR_COLOR
                )

            # Percentage indicator.
            percentage = progress * 100

            draw.text(
                (
                    bar_x,
                    bar_y - 19
                ),
                f"{percentage:.1f}%",
                font=font,
                fill=(255, 255, 255)
            )

    return canvas

# ============================================================
# VIDEO RENDERING
# ============================================================

def render_video(selected):

    OUTPUT_DIR.mkdir(exist_ok=True)

    total_frames = int((MAX_DURATION + START_DELAY) * FPS)

    print("\nStarting video rendering...")
    print(f"Output resolution: {VIDEO_WIDTH}x{VIDEO_HEIGHT}")
    print(f"FPS: {FPS}")
    print(f"Maximum duration: {MAX_DURATION} seconds")
    print(f"Total output frames: {total_frames:,}")

    command = [

        FFMPEG_PATH,
        "-y",

        # Input: raw RGB frames from Python
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{VIDEO_WIDTH}x{VIDEO_HEIGHT}",
        "-r", str(FPS),
        "-i", "-",

        # No audio
        "-an",

        # H.264 encoding
        "-c:v", "libx264",
        "-preset", VIDEO_PRESET,
        "-crf", str(VIDEO_CRF),

        # Standard Windows-compatible pixel format
        "-pix_fmt", "yuv420p",

        # Improve MP4 compatibility and streaming
        "-movflags", "+faststart",

        str(OUTPUT_FILE)

    ]

    process = subprocess.Popen(
        command,
        stdin=subprocess.PIPE
    )

    try:

        for frame_number in range(total_frames):

            video_time = frame_number / FPS

            frame = compose_frame(
                selected,
                video_time,
                frame_number
            )

            process.stdin.write(frame.tobytes())

            if frame_number % FPS == 0:

                elapsed = frame_number / FPS

                print(
                    f"Rendered {frame_number:,} / "
                    f"{total_frames:,} frames "
                    f"({elapsed:.0f}s)",
                    flush=True
                )

        process.stdin.close()

        return_code = process.wait()

        if return_code != 0:
            raise RuntimeError(
                f"FFmpeg exited with code {return_code}"
            )

    except Exception:

        if process.poll() is None:
            process.kill()

        process.wait()
        raise

    print("\nVideo rendering completed!")
    print(f"Output: {OUTPUT_FILE}")


# ============================================================
# MAIN
# ============================================================

def main():

    print("Loading CSV data...")

    data = load_data()

    print(f"Loaded {len(data)} implementations.")

    print("\nSelecting implementations...")

    selected = select_implementations(data)

    print("\nValidating recordings...")

    validate_recordings(selected)

    print("\nSelected implementations:")

    for item in selected:
        print(
            f"  {item['label']} "
            f"({item['size']}x{item['size']})"
        )

    render_video(selected)


if __name__ == "__main__":
    main()
