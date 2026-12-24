import os
import sys
import unittest
from pathlib import Path

from helper import FileHandler


@unittest.skipIf(sys.platform == "win32", "Non-Windows behavior")
class PlatformTests(unittest.TestCase):
    def test_stats_skips_windows_permissions(self):
        path = Path(__file__)
        result = FileHandler.stats(path)
        self.assertIsNone(result["error"])
        self.assertIsNone(result["owner"])
        self.assertIsNone(result["read"])
        self.assertEqual(result["created"], getattr(os.stat(path), "st_birthtime", None))
        self.assertEqual(result["size"], path.stat().st_size)
        self.assertEqual(result["sha256"], FileHandler.hash(path))

    def test_windows_helpers_fail_only_when_called(self):
        from helper.win import Windows

        with self.assertRaisesRegex(NotImplementedError, "Windows"):
            Windows.account_name("S-1-1-0")
        with self.assertRaisesRegex(NotImplementedError, "Windows"):
            Windows.get_permissions(__file__)
