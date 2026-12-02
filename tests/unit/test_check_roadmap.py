"""Tests for scripts/check_roadmap.py (roadmap checkbox evidence + staleness line).

Fictional fixtures only (S12). Standard-library unittest so it needs no dependency;
pytest collects it too.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

REPO = Path(__file__).resolve().parents[2]
TODAY = dt.date(2026, 12, 2)


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "check_roadmap", REPO / "scripts" / "check_roadmap.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_roadmap"] = module
    spec.loader.exec_module(module)
    return module


cr = _load()


class RoadmapCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "example-repo"
        (self.root / "tests" / "invariants").mkdir(parents=True)
        (self.root / "tests" / "invariants" / "test_example.py").write_text(
            "class TestExample:\n    def test_thing(self) -> None: ...\n\n"
            "async def test_async_thing() -> None: ...\n"
        )

    def run_check(
        self, body: str, date_line: str | None = "2026-12-01"
    ) -> tuple[list[str], list[str]]:
        head = "# Example roadmap\n\n"
        if date_line is not None:
            head += f"Last reconciled with private plan: {date_line}\n\n"
        result: tuple[list[str], list[str]] = cr.check(head + body, self.root, TODAY)
        return result

    # --- staleness line -------------------------------------------------

    def test_valid_recent_date_passes(self) -> None:
        errors, warnings = self.run_check("- [ ] nothing ticked\n")
        self.assertEqual((errors, warnings), ([], []))

    def test_missing_date_line_fails(self) -> None:
        errors, _ = self.run_check("- [ ] x\n", date_line=None)
        self.assertEqual(len(errors), 1)
        self.assertIn("reconciled", errors[0])

    def test_malformed_date_fails(self) -> None:
        for bad in ("UNRECONCILED", "2026-13-40", "02/12/2026"):
            with self.subTest(bad=bad):
                errors, _ = self.run_check("- [ ] x\n", date_line=bad)
                self.assertEqual(len(errors), 1)

    def test_future_date_fails(self) -> None:
        errors, _ = self.run_check("- [ ] x\n", date_line="2026-12-03")
        self.assertEqual(len(errors), 1)
        self.assertIn("future", errors[0])

    def test_old_date_only_warns(self) -> None:
        errors, warnings = self.run_check("- [ ] x\n", date_line="2026-10-01")
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)

    def test_exactly_thirty_days_old_does_not_warn(self) -> None:
        errors, warnings = self.run_check("- [ ] x\n", date_line="2026-11-02")
        self.assertEqual((errors, warnings), ([], []))

    # --- ticked boxes ---------------------------------------------------

    def test_ticked_without_marker_fails(self) -> None:
        errors, _ = self.run_check("- [x] did a thing\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("marker", errors[0])

    def test_uppercase_x_is_also_ticked(self) -> None:
        errors, _ = self.run_check("- [X] did a thing\n")
        self.assertEqual(len(errors), 1)

    def test_ticked_with_existing_test_file_passes(self) -> None:
        body = "- [x] done (test: tests/invariants/test_example.py)\n"
        self.assertEqual(self.run_check(body)[0], [])

    def test_ticked_with_existing_named_test_passes(self) -> None:
        for name in ("test_thing", "TestExample", "test_async_thing"):
            with self.subTest(name=name):
                body = f"- [x] done (test: tests/invariants/test_example.py::{name})\n"
                self.assertEqual(self.run_check(body)[0], [])

    def test_missing_file_fails(self) -> None:
        body = "- [x] done (test: tests/invariants/test_nope.py)\n"
        errors, _ = self.run_check(body)
        self.assertEqual(len(errors), 1)
        self.assertIn("does not exist", errors[0])

    def test_missing_name_fails(self) -> None:
        body = "- [x] done (test: tests/invariants/test_example.py::test_other)\n"
        errors, _ = self.run_check(body)
        self.assertEqual(len(errors), 1)
        self.assertIn("test_other", errors[0])

    def test_name_must_be_a_definition_not_a_substring(self) -> None:
        body = "- [x] done (test: tests/invariants/test_example.py::test_thin)\n"
        self.assertEqual(len(self.run_check(body)[0]), 1)

    def test_bad_identifier_after_double_colon_fails(self) -> None:
        body = "- [x] done (test: tests/invariants/test_example.py::a b)\n"
        self.assertEqual(len(self.run_check(body)[0]), 1)

    def test_several_markers_all_checked(self) -> None:
        body = (
            "- [x] done (test: tests/invariants/test_example.py) "
            "(test: tests/invariants/test_nope.py)\n"
        )
        self.assertEqual(len(self.run_check(body)[0]), 1)

    def test_human_marker_passes_and_empty_human_fails(self) -> None:
        self.assertEqual(
            self.run_check("- [x] cred made (human: stored in vault)\n")[0], []
        )
        self.assertEqual(len(self.run_check("- [x] cred made (human: )\n")[0]), 1)

    def test_unticked_box_with_bad_marker_is_ignored(self) -> None:
        body = "- [ ] later (test: ../../etc/passwd)\n"
        self.assertEqual(self.run_check(body)[0], [])

    # --- path containment (security) -----------------------------------

    def test_path_traversal_rejected(self) -> None:
        outside = self.root.parent / "outside.py"
        outside.write_text("def test_x(): ...\n")
        for p in (
            "../outside.py",
            "tests/../../outside.py",
            "tests/../tests/invariants/test_example.py",
        ):
            with self.subTest(p=p):
                errors, _ = self.run_check(f"- [x] done (test: {p})\n")
                self.assertEqual(len(errors), 1)

    def test_absolute_path_rejected(self) -> None:
        target = self.root / "tests" / "invariants" / "test_example.py"
        for p in (
            str(target),
            "/etc/hostname",
            "C:/tests/x.py",
            "tests\\invariants\\test_example.py",
        ):
            with self.subTest(p=p):
                errors, _ = self.run_check(f"- [x] done (test: {p})\n")
                self.assertEqual(len(errors), 1)

    def test_path_outside_tests_dir_rejected(self) -> None:
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "helper.py").write_text("def test_x(): ...\n")
        errors, _ = self.run_check("- [x] done (test: scripts/helper.py)\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("tests/", errors[0])

    def test_symlink_escaping_repo_rejected(self) -> None:
        outside = self.root.parent / "secret_like.py"
        outside.write_text("def test_x(): ...\n")
        link = self.root / "tests" / "link.py"
        link.symlink_to(outside)
        errors, _ = self.run_check("- [x] done (test: tests/link.py)\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("outside", errors[0])

    def test_directory_is_not_a_test_file(self) -> None:
        errors, _ = self.run_check("- [x] done (test: tests/invariants)\n")
        self.assertEqual(len(errors), 1)

    def test_errors_carry_line_numbers_but_never_file_contents(self) -> None:
        (self.root / "tests" / "invariants" / "test_example.py").write_text(
            "TOKEN_LIKE = 'do-not-print-me'\n"
        )
        body = "- [x] done (test: tests/invariants/test_example.py::test_missing)\n"
        errors, _ = self.run_check(body)
        self.assertEqual(len(errors), 1)
        self.assertRegex(errors[0], r"line \d+")
        self.assertNotIn("do-not-print-me", errors[0])

    # --- command line ---------------------------------------------------

    def test_main_exit_codes(self) -> None:
        roadmap = self.root / "roadmap.md"
        today = dt.datetime.now(tz=dt.UTC).date().isoformat()
        roadmap.write_text(
            f"# R\n\nLast reconciled with private plan: {today}\n- [ ] x\n"
        )
        self.assertEqual(
            cr.main(["--roadmap", str(roadmap), "--repo-root", str(self.root)]), 0
        )
        roadmap.write_text(
            f"# R\n\nLast reconciled with private plan: {today}\n- [x] x\n"
        )
        self.assertEqual(
            cr.main(["--roadmap", str(roadmap), "--repo-root", str(self.root)]), 1
        )

    def test_main_missing_roadmap_fails(self) -> None:
        missing = self.root / "nope.md"
        self.assertEqual(
            cr.main(["--roadmap", str(missing), "--repo-root", str(self.root)]), 1
        )

    def test_real_roadmap_passes(self) -> None:
        text = (REPO / "docs" / "plan" / "roadmap.md").read_text()
        errors, _ = cr.check(text, REPO, dt.datetime.now(tz=dt.UTC).date())
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
