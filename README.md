# JSON to SRT subtitle converter

Converts a Vox transcript JSON file (`file.json`) into a subtitle file (`file.srt`).
The SRT file is saved in the same folder as the JSON file.

You need only Python 3. You do not need to install anything else.

## 1. Check that you have Python 3

- **macOS / Linux:** Python 3 is usually installed already.
  On macOS, if a window asks you to install "command line developer tools", click **Install**.
- **Windows:** Download Python from <https://www.python.org/downloads/> and install it.

## 2. Convert a file

**Windows:** Drag the JSON file onto `convert-windows.bat`.

**macOS:** Double-click `convert-mac.command`.
Drag the JSON file into the window that opens, then press Enter.
If macOS blocks the file, right-click it and select **Open**.

**Terminal:**

```
python3 convert.py file.json     # macOS / Linux
py convert.py file.json          # Windows
```

You can give more than one file: `python3 convert.py a.json b.json` (Windows: `py convert.py a.json b.json`).

## Input format

The input is the response of `GET /api/v1/jobs/{job_id}` from the Vox API.
The converter reads the `segments` list. A file that holds only the `segments` list also works.

## How the subtitles are made

- Timing comes from `start_time` and `end_time` (in seconds).
  Segments without these values, or where the end is not after the start, are skipped.
  A warning is shown for each skipped segment.
- The speaker name is shown only when the speaker changes.
- Each subtitle has at most 2 lines of 42 characters.
  Long segments are split into several subtitles. Their time is divided by text length.

## Run the tests

```
python3 -m unittest test_convert
```
