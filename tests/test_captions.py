import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from voiceover_sync.captions import Word, group_words, to_ass, to_srt, to_vtt
from voiceover_sync.cues import build_cues


def sample_words():
    return [
        Word("What", 0.0, 0.22),
        Word("happens", 0.24, 0.58),
        Word("if", 0.60, 0.72),
        Word("you", 0.74, 0.90),
        Word("never", 0.92, 1.24),
        Word("sleep", 1.26, 1.62),
        Word("again?", 1.64, 2.10),
        Word("Your", 2.80, 3.02),
        Word("brain", 3.04, 3.40),
        Word("stops", 3.42, 3.78),
    ]


class TestGrouping(unittest.TestCase):
    def test_pause_starts_new_caption(self):
        captions = group_words(sample_words())
        texts = [c.text for c in captions]
        self.assertIn("Your brain stops", texts[-1])

    def test_max_words_respected(self):
        captions = group_words(sample_words(), max_words=3)
        self.assertTrue(all(len(c.words) <= 3 for c in captions))

    def test_empty_input(self):
        self.assertEqual(group_words([]), [])


class TestFormats(unittest.TestCase):
    def setUp(self):
        self.captions = group_words(sample_words())

    def test_srt_shape(self):
        srt = to_srt(self.captions)
        self.assertIn("00:00:00,000 -->", srt)
        self.assertTrue(srt.startswith("1\n"))

    def test_vtt_header(self):
        self.assertTrue(to_vtt(self.captions).startswith("WEBVTT"))

    def test_ass_has_karaoke(self):
        ass = to_ass(self.captions)
        self.assertIn("\\k", ass)
        self.assertIn("Dialogue:", ass)


class TestCues(unittest.TestCase):
    def test_cues_include_line_start_and_pop(self):
        cues = build_cues(sample_words())
        types = {c["type"] for c in cues}
        self.assertIn("line_start", types)
        self.assertIn("whoosh", types)
        self.assertIn("pop", types)  # "never" is an emphasis word

    def test_cues_sorted_by_time(self):
        cues = build_cues(sample_words())
        times = [c["time"] for c in cues]
        self.assertEqual(times, sorted(times))


if __name__ == "__main__":
    unittest.main()
