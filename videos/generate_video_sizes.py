"""
Generate video{i}_sizes chunk-size files from source videos via ffmpeg.

Output layout (per video):
  data/videos/video{i}_sizes/video_size_0 .. video_size_5

Each file has one chunk size in bytes per line (4-second segments).
Writes NUM_CHUNK_LINES=49 lines per file (Pensieve convention; index 0 is padding).

Simulation uses TOTAL_VIDEO_CHUNK=48 in baseline_special/utils/constants.py
(the first chunk is not counted in training/eval to avoid its transient effect).
Do not change constants.py to 49.
"""
from __future__ import annotations

import argparse
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Lines written per video_size_* file (Pensieve / existing video1_sizes format)
NUM_CHUNK_LINES = 49
# Simulation chunk count — keep constants.py at 48; do not change to match NUM_CHUNK_LINES
SIM_VIDEO_CHUNK = 48
CHUNK_DURATION_SEC = 4
MAX_SOURCE_DURATION_SEC = NUM_CHUNK_LINES * CHUNK_DURATION_SEC  # 196s

# (video_size index, target kbps, ffmpeg scale WxH) — Pensieve ladder
BITRATE_LADDER = [
    (0, 300, "320:180"),
    (1, 750, "640:360"),
    (2, 1200, "768:432"),
    (3, 1850, "1024:576"),
    (4, 2850, "1280:720"),
    (5, 4300, "1920:1080"),
]

VIDEO_DIR_PATTERN = re.compile(r"^video(\d+)_sizes$")
SUPPORTED_INPUT_SUFFIXES = {
    ".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v", ".y4m", ".mxf",
}


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def videos_root(root: Path) -> Path:
    return root / "data" / "videos"


def check_ffmpeg(print_version: bool = False) -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit(
            "ffmpeg not found in PATH. Install ffmpeg and ensure it is on PATH.\n"
            "  Windows: winget install ffmpeg   OR   choco install ffmpeg\n"
            "  Check:   ffmpeg -version\n"
            "  https://ffmpeg.org/download.html"
        )
    if print_version:
        result = subprocess.run(
            [exe, "-version"],
            capture_output=True,
            text=True,
            check=False,
        )
        first_line = (result.stdout or result.stderr).splitlines()[0] if result.stdout or result.stderr else ""
        print(f"ffmpeg: {exe}")
        print(first_line)
    return exe


def existing_video_indices(vroot: Path) -> list[int]:
    if not vroot.is_dir():
        return []
    indices = []
    for p in vroot.iterdir():
        if p.is_dir():
            m = VIDEO_DIR_PATTERN.match(p.name)
            if m:
                indices.append(int(m.group(1)))
    return sorted(indices)


def next_video_index(vroot: Path, start_index: int | None) -> int:
    if start_index is not None:
        return start_index
    indices = existing_video_indices(vroot)
    return (max(indices) + 1) if indices else 1


def collect_input_videos(inputs: list[str], input_dir: str | None) -> list[Path]:
    paths: list[Path] = []
    for raw in inputs:
        p = Path(raw).expanduser().resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Input video not found: {p}")
        if p.suffix.lower() not in SUPPORTED_INPUT_SUFFIXES:
            raise ValueError(f"Unsupported format {p.suffix} for {p}")
        paths.append(p)

    if input_dir:
        idir = Path(input_dir).expanduser().resolve()
        if not idir.is_dir():
            raise NotADirectoryError(f"Input directory not found: {idir}")
        for p in sorted(idir.iterdir()):
            if p.is_file() and p.suffix.lower() in SUPPORTED_INPUT_SUFFIXES:
                paths.append(p)

    # stable order, no duplicates
    seen = set()
    unique: list[Path] = []
    for p in paths:
        key = str(p)
        if key not in seen:
            seen.add(key)
            unique.append(p)
    return unique


def probe_duration_sec(source: Path) -> float:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return float("nan")
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(source),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return float(result.stdout.strip())
    except ValueError:
        return float("nan")


def run_ffmpeg_segment(
    ffmpeg: str,
    source: Path,
    scale: str,
    bitrate_kbps: int,
    segment_glob: Path,
    start_offset_sec: float = 0,
) -> None:
    out_pattern = str(segment_glob.parent / (segment_glob.name + "%03d.ts"))
    bufsize_k = bitrate_kbps * 2
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
    ]
    if start_offset_sec > 0:
        cmd.extend(["-ss", str(start_offset_sec)])
    cmd.extend([
        "-i",
        str(source),
        "-t",
        str(MAX_SOURCE_DURATION_SEC),
        "-vf",
        f"scale={scale}",
        "-c:v",
        "libx264",
        "-b:v",
        f"{bitrate_kbps}k",
        "-maxrate",
        f"{bitrate_kbps}k",
        "-bufsize",
        f"{bufsize_k}k",
        "-force_key_frames",
        f"expr:gte(t,n_forced*{CHUNK_DURATION_SEC})",
        "-f",
        "segment",
        "-segment_time",
        str(CHUNK_DURATION_SEC),
        "-reset_timestamps",
        "1",
        out_pattern,
    ])
    subprocess.run(cmd, check=True)


def chunk_sizes_from_segments(segment_dir: Path, prefix: str) -> list[int]:
    files = sorted(segment_dir.glob(f"{prefix}*.ts"))
    if not files:
        raise RuntimeError(f"No segments produced with prefix {prefix!r} in {segment_dir}")
    sizes = [f.stat().st_size for f in files]
    if len(sizes) < NUM_CHUNK_LINES:
        raise RuntimeError(
            f"Only {len(sizes)} chunks produced (need {NUM_CHUNK_LINES}). "
            f"Source may be shorter than {MAX_SOURCE_DURATION_SEC}s."
        )
    return sizes[:NUM_CHUNK_LINES]


def write_video_sizes(out_dir: Path, sizes_by_level: dict[int, list[int]]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for level in range(6):
        path = out_dir / f"video_size_{level}"
        with path.open("w", encoding="utf-8") as f:
            for size in sizes_by_level[level]:
                f.write(f"{size}\n")


def process_one_video(
    ffmpeg: str,
    source: Path,
    out_dir: Path,
    keep_temp: bool,
    start_offset_sec: float = 0,
) -> None:
    print(f"  source: {source.name}")
    if start_offset_sec > 0:
        end = start_offset_sec + MAX_SOURCE_DURATION_SEC
        print(f"  segment: {start_offset_sec:.3f}s .. {end:.3f}s")
    print(f"  output: {out_dir}")

    sizes_by_level: dict[int, list[int]] = {}
    tmp_root = out_dir.parent / f".tmp_{out_dir.name}"
    if tmp_root.exists():
        shutil.rmtree(tmp_root)

    try:
        for level, bitrate_kbps, scale in BITRATE_LADDER:
            work = tmp_root / f"level_{level}"
            work.mkdir(parents=True, exist_ok=True)
            prefix = f"seg_{level}_"
            print(f"    encoding level {level} ({bitrate_kbps} kbps, {scale}) ...")
            run_ffmpeg_segment(
                ffmpeg,
                source,
                scale,
                bitrate_kbps,
                work / prefix,
                start_offset_sec=start_offset_sec,
            )
            sizes_by_level[level] = chunk_sizes_from_segments(work, prefix)

        write_video_sizes(out_dir, sizes_by_level)
    finally:
        if keep_temp:
            print(f"    temp kept at: {tmp_root}")
        elif tmp_root.exists():
            shutil.rmtree(tmp_root, ignore_errors=True)


def format_config_snippet(indices: list[int], base_dir_prefix: str = "") -> str:
    lines = ["# Add to config.py video_size_dirs if not using auto-discovery:"]
    for i in indices:
        lines.append(
            f"    'video{i}': {base_dir_prefix!r} + 'data/videos/video{i}_sizes/',"
        )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate video{i}_sizes from source videos using ffmpeg.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "inputs",
        nargs="*",
        help="Source video file(s). Can be empty if --input-dir is set.",
    )
    parser.add_argument(
        "--input-dir",
        type=str,
        default=None,
        help="Directory containing source videos (processed in sorted name order).",
    )
    parser.add_argument(
        "--start-index",
        type=int,
        default=None,
        help="First index i for video{i}_sizes. Default: max existing index + 1.",
    )
    parser.add_argument(
        "--videos-dir",
        type=str,
        default=None,
        help="Override output root (default: <project>/data/videos).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing video{i}_sizes directories.",
    )
    parser.add_argument(
        "--keep-temp",
        action="store_true",
        help="Keep temporary segment files for debugging.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned video{i}_sizes names only.",
    )
    parser.add_argument(
        "--check-ffmpeg",
        action="store_true",
        help="Only verify ffmpeg is installed and print its version, then exit.",
    )
    parser.add_argument(
        "--splits",
        type=int,
        default=1,
        help=(
            "From a single input, extract N consecutive windows (each "
            f"{MAX_SOURCE_DURATION_SEC}s) into video{{i}}_sizes .. video{{i+N-1}}_sizes. "
            "Requires exactly one input file. No looping."
        ),
    )
    args = parser.parse_args()

    if args.check_ffmpeg:
        check_ffmpeg(print_version=True)
        print("OK: ffmpeg is available.")
        return

    root = project_root()
    vroot = Path(args.videos_dir).expanduser().resolve() if args.videos_dir else videos_root(root)
    sources = collect_input_videos(args.inputs, args.input_dir)

    if not sources:
        parser.error("No input videos. Pass file path(s) and/or --input-dir.")
    if args.splits < 1:
        parser.error("--splits must be >= 1.")
    if args.splits > 1 and len(sources) != 1:
        parser.error("--splits requires exactly one input video.")

    ffmpeg = check_ffmpeg()
    idx = next_video_index(vroot, args.start_index)
    # (video index, source path, output dir, start time in seconds)
    assigned: list[tuple[int, Path, Path, float]] = []

    if args.splits > 1:
        src = sources[0]
        duration = probe_duration_sec(src)
        need_sec = args.splits * MAX_SOURCE_DURATION_SEC
        if not math.isnan(duration) and duration < need_sec:
            sys.exit(
                f"Source too short for --splits {args.splits}: "
                f"duration={duration:.3f}s, need>={need_sec}s."
            )
        for k in range(args.splits):
            offset = k * MAX_SOURCE_DURATION_SEC
            out_dir = vroot / f"video{idx + k}_sizes"
            if out_dir.exists() and not args.overwrite:
                sys.exit(
                    f"Output exists: {out_dir}\n"
                    "Use --overwrite or choose a different --start-index."
                )
            assigned.append((idx + k, src, out_dir, offset))
    else:
        for src in sources:
            out_dir = vroot / f"video{idx}_sizes"
            if out_dir.exists() and not args.overwrite:
                sys.exit(
                    f"Output exists: {out_dir}\n"
                    "Use --overwrite or choose a different --start-index."
                )
            assigned.append((idx, src, out_dir, 0.0))
            idx += 1

    print(f"Project root: {root}")
    print(f"Videos dir:   {vroot}")
    print(f"Output lines: {NUM_CHUNK_LINES} per video_size_* file ({CHUNK_DURATION_SEC}s each)")
    print(f"Simulation:   {SIM_VIDEO_CHUNK} chunks (see constants.py; first chunk skipped in train/eval)\n")

    if args.dry_run:
        for i, src, out_dir, offset in assigned:
            end = offset + MAX_SOURCE_DURATION_SEC
            print(
                f"  video{i} <- {src.name}  [{offset:.0f}s..{end:.0f}s]  ->  {out_dir}"
            )
        return

    vroot.mkdir(parents=True, exist_ok=True)
    created_indices: list[int] = []

    for i, src, out_dir, offset in assigned:
        print(f"\n=== video{i}_sizes ===")
        if out_dir.exists():
            shutil.rmtree(out_dir)
        process_one_video(
            ffmpeg, src, out_dir, args.keep_temp, start_offset_sec=offset
        )
        created_indices.append(i)
        print(f"  done: {out_dir}")

    print("\n=== Summary ===")
    for i in created_indices:
        print(f"  video{i}  ->  {vroot / f'video{i}_sizes'}")


if __name__ == "__main__":
    main()
