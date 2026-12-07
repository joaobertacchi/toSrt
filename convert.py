#!/usr/bin/env python3
"""Convert a Vox transcript JSON file into an SRT subtitle file.

Usage:
    python3 convert.py file.json [more.json ...]

Each input "file.json" creates "file.srt" in the same folder.
The input is the response of GET /api/v1/jobs/{job_id}
(an object with a "segments" list), or the "segments" list itself.
"""

import json
import os
import sys
import textwrap
from pathlib import Path

MAX_LINE = 42  # characters per subtitle line
MAX_LINES = 2  # lines per subtitle entry


def srt_time(seconds):
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def split_chunks(text):
    """Wrap text into lines, then group them into chunks of MAX_LINES lines."""
    lines = textwrap.wrap(text, MAX_LINE)
    return ["\n".join(lines[i:i + MAX_LINES]) for i in range(0, len(lines), MAX_LINES)]


def segments_to_entries(segments):
    """Return a list of (start, end, text) tuples."""
    entries = []
    last_speaker = None
    for i, seg in enumerate(segments, 1):
        start, end = seg.get("start_time"), seg.get("end_time")
        text = " ".join((seg.get("content") or "").split())
        if start is None or end is None:
            print(f"  Warning: segment {i} has no start/end time, skipped.")
            continue
        if end <= start:
            print(f"  Warning: segment {i} end time is not after start time, skipped.")
            continue
        if not text:
            continue

        speaker = seg.get("speaker") or ""
        if speaker and speaker != last_speaker:
            text = f"{speaker}: {text}"
        last_speaker = speaker

        chunks = split_chunks(text)
        sizes = [len(c.replace("\n", "")) for c in chunks]
        total = sum(sizes)
        t = start
        for chunk, size in zip(chunks, sizes):
            chunk_end = t + (end - start) * size / total
            entries.append((t, chunk_end, chunk))
            t = chunk_end
    return entries


def to_srt(entries):
    blocks = []
    for n, (start, end, text) in enumerate(entries, 1):
        blocks.append(f"{n}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n")
    return "\n".join(blocks) + "\n"


def convert(json_path):
    json_path = Path(json_path)
    data = json.loads(json_path.read_text(encoding="utf-8-sig"))
    segments = data.get("segments") if isinstance(data, dict) else data
    if not segments:
        raise ValueError("no subtitle segments found in this file")
    entries = segments_to_entries(segments)
    if not entries:
        raise ValueError("no segments with valid times found, no file created")
    srt_path = json_path.with_suffix(".srt")
    srt_path.write_text(to_srt(entries), encoding="utf-8")
    return srt_path


def main(args):
    if not args:
        try:
            path = input("Drag the JSON file into this window, then press Enter: ")
        except EOFError:
            path = ""
        path = path.strip().strip("'\"")
        if os.sep == "/":  # macOS/Linux terminals escape spaces as "\ "
            path = path.replace("\\ ", " ")
        if not path:
            print("No file given. Usage: python3 convert.py file.json"
                  " (Windows: py convert.py file.json)")
            return 1
        args = [path]
    failed = False
    for arg in args:
        print(f"Converting {arg}")
        try:
            print(f"  Created {convert(arg)}")
        except Exception as e:
            print(f"  Error: {e}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
