import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import convert


def seg(start, end, content, speaker="A"):
    return {"timestamp": 0, "start_time": start, "end_time": end,
            "speaker": speaker, "content": content}


class TestConvert(unittest.TestCase):
    def test_srt_time(self):
        self.assertEqual(convert.srt_time(0), "00:00:00,000")
        self.assertEqual(convert.srt_time(3723.4567), "01:02:03,457")

    def test_speaker_only_on_change(self):
        entries = convert.segments_to_entries([
            seg(0, 1, "Hi", "A"), seg(1, 2, "Again", "A"), seg(2, 3, "Yo", "B"),
        ])
        self.assertEqual([e[2] for e in entries], ["A: Hi", "Again", "B: Yo"])

    def test_null_times_skipped(self):
        entries = convert.segments_to_entries([seg(None, None, "x"), seg(1, 2, "y")])
        self.assertEqual(len(entries), 1)

    def test_long_segment_split_proportionally(self):
        text = " ".join(["word"] * 60)  # ~300 chars
        entries = convert.segments_to_entries([seg(10, 20, text, "")])
        self.assertGreater(len(entries), 1)
        self.assertEqual(entries[0][0], 10)
        self.assertAlmostEqual(entries[-1][1], 20)
        for a, b in zip(entries, entries[1:]):
            self.assertAlmostEqual(a[1], b[0])
        for _, _, chunk in entries:
            lines = chunk.split("\n")
            self.assertLessEqual(len(lines), convert.MAX_LINES)
            self.assertTrue(all(len(l) <= convert.MAX_LINE for l in lines))

    def test_end_to_end_job_response(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "file.json"
            p.write_text(json.dumps({"id": "x", "segments": [seg(1.5, 3, "Olá mundo")]}),
                         encoding="utf-8")
            out = convert.convert(p)
            self.assertEqual(out.name, "file.srt")
            self.assertEqual(out.read_text(encoding="utf-8"),
                             "1\n00:00:01,500 --> 00:00:03,000\nA: Olá mundo\n\n")

    def test_bad_durations_skipped(self):
        entries = convert.segments_to_entries([seg(5, 5, "x"), seg(10, 2, "y"), seg(1, 2, "z")])
        self.assertEqual([e[2] for e in entries], ["A: z"])

    def test_bom_input(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "f.json"
            p.write_text(json.dumps([seg(0, 1, "x")]), encoding="utf-8-sig")
            self.assertTrue(convert.convert(p).exists())

    def test_no_valid_segments_writes_no_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "f.json"
            p.write_text(json.dumps([seg(None, None, "x")]), encoding="utf-8")
            with self.assertRaises(ValueError):
                convert.convert(p)
            self.assertFalse((Path(d) / "f.srt").exists())

    @unittest.skipIf(os.sep != "/", "macOS/Linux only")
    def test_dragged_path_with_escaped_spaces(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "my file.json"
            p.write_text(json.dumps([seg(0, 1, "x")]), encoding="utf-8")
            escaped = str(p).replace(" ", "\\ ")
            with mock.patch("builtins.input", return_value=escaped + " "):
                self.assertEqual(convert.main([]), 0)
            self.assertTrue((Path(d) / "my file.srt").exists())

    def test_empty_interactive_input(self):
        with mock.patch("builtins.input", return_value="  "):
            self.assertEqual(convert.main([]), 1)

    def test_bare_segment_list(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "f.json"
            p.write_text(json.dumps([seg(0, 1, "x")]), encoding="utf-8")
            self.assertTrue(convert.convert(p).exists())


if __name__ == "__main__":
    unittest.main()
