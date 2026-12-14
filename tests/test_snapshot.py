import json
from pathlib import Path
import subprocess
import sys
import unittest

from examples.snapshot import reading_state


class ReadingStateTest(unittest.TestCase):
    def test_exact_freshness_boundary_is_available(self):
        self.assertEqual(reading_state(70, 100, 30), 'available')

    def test_older_timestamp_is_stale(self):
        self.assertEqual(reading_state(69, 100, 30), 'stale')

    def test_missing_timestamp_is_unknown(self):
        self.assertEqual(reading_state(None, 100, 30), 'unknown')

    def test_future_timestamp_is_unknown(self):
        self.assertEqual(reading_state(101, 100, 30), 'unknown')

    def test_invalid_freshness_window_is_rejected(self):
        with self.assertRaises(ValueError):
            reading_state(100, 100, -1)

    def test_cli_matches_committed_fixture(self):
        root = Path(__file__).resolve().parents[1]
        run = subprocess.run([sys.executable, '-B', '-m', 'examples.snapshot'],
                             cwd=root, check=True, capture_output=True, text=True)
        self.assertEqual(json.loads(run.stdout), {
            'fresh-sample': 'available', 'old-sample': 'stale',
            'missing-sample': 'unknown', 'future-sample': 'unknown',
        })
