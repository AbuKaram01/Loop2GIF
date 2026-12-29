# SPDX-FileCopyrightText: 2026 AbuKaram01
# SPDX-License-Identifier: MIT
"""Layer rules: ui -> services -> core. A lower layer never imports a higher one."""

import ast
import unittest
from pathlib import Path

from tests import SOURCE_DIR

PACKAGE_DIR = SOURCE_DIR / "loop2gif"
RULES = {
    "core": ("gi", "loop2gif.services", "loop2gif.ui", "loop2gif.main", "loop2gif.app_info"),
    "services": ("loop2gif.ui", "loop2gif.main"),
}


def imported_modules(path: Path) -> set[str]:
    modules = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def is_forbidden(module: str, forbidden: tuple[str, ...]) -> bool:
    return any(module == name or module.startswith(name + ".") for name in forbidden)


class LayerTests(unittest.TestCase):
    def test_lower_layers_do_not_import_higher_ones(self):
        for layer, forbidden in RULES.items():
            for path in sorted((PACKAGE_DIR / layer).glob("*.py")):
                with self.subTest(file=f"{layer}/{path.name}"):
                    bad = [m for m in imported_modules(path) if is_forbidden(m, forbidden)]
                    self.assertEqual(bad, [])

    def test_every_source_file_has_a_license_header(self):
        for path in PACKAGE_DIR.rglob("*.py"):
            with self.subTest(file=str(path.relative_to(PACKAGE_DIR))):
                self.assertIn("SPDX-License-Identifier: MIT", path.read_text().splitlines()[1])


if __name__ == "__main__":
    unittest.main()
