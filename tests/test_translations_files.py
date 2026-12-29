# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""The .po files stay complete and consistent with the code."""

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from loop2gif.core.languages import ENGLISH, LANGUAGES
from tests import SOURCE_DIR

ROOT = SOURCE_DIR.parent
PO_DIR = ROOT / "po"
MARKER = re.compile(r"(?<![A-Za-z0-9_])(?:_|N_)\(")


def linguas() -> list[str]:
    return PO_DIR.joinpath("LINGUAS").read_text().split()


class TranslationFilesTests(unittest.TestCase):
    def test_linguas_matches_the_language_list(self):
        expected = sorted(language.code for language in LANGUAGES if language != ENGLISH)
        self.assertEqual(sorted(linguas()), expected)

    def test_every_language_has_a_po_file(self):
        for code in linguas():
            with self.subTest(code=code):
                self.assertTrue((PO_DIR / f"{code}.po").is_file())

    def test_potfiles_lists_every_file_with_translatable_text(self):
        listed = set(PO_DIR.joinpath("POTFILES.in").read_text().split())
        found = {
            str(path.relative_to(ROOT))
            for path in (SOURCE_DIR / "loop2gif").rglob("*.py")
            if MARKER.search(path.read_text())
        }
        self.assertEqual(listed, found)

    @unittest.skipUnless(shutil.which("msgfmt"), "msgfmt is not installed")
    def test_po_files_are_valid_and_complete(self):
        for code in linguas():
            with self.subTest(code=code):
                result = subprocess.run(
                    [
                        "msgfmt",
                        "--check",
                        "--check-format",
                        "--statistics",
                        "-o",
                        "/dev/null",
                        str(PO_DIR / f"{code}.po"),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("untranslated", result.stderr)
                self.assertNotIn("fuzzy", result.stderr)

    @unittest.skipUnless(shutil.which("xgettext") and shutil.which("msgcmp"), "gettext is missing")
    def test_template_and_po_files_match_the_code(self):
        template = PO_DIR / "loop2gif.pot"
        with tempfile.TemporaryDirectory() as directory:
            fresh = Path(directory) / "fresh.pot"
            subprocess.run(
                [
                    "xgettext",
                    "--files-from=po/POTFILES.in",
                    "--directory=.",
                    "--keyword=_",
                    "--keyword=N_",
                    "--from-code=UTF-8",
                    "-o",
                    str(fresh),
                ],
                cwd=ROOT,
                check=True,
            )
            pairs = [(template, fresh), (fresh, template)]
            pairs += [(PO_DIR / f"{code}.po", template) for code in linguas()]
            for first, second in pairs:
                with self.subTest(first=first.name, second=second.name):
                    result = subprocess.run(
                        ["msgcmp", "--use-untranslated", str(first), str(second)],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(result.stderr.strip(), "")


if __name__ == "__main__":
    unittest.main()
