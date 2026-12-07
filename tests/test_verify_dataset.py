"""Verify integrity and result gates without running equilibrium solvers."""
from copy import deepcopy
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from verify_dataset import ROOT, check_result, load_dataset


class VerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        manifest, cls.entries = load_dataset(ROOT)
        cls.record = manifest["benchmarks"]["mhd_stable"]
        cls.objectives = cls.record["expected_objectives"]
        cls.violations = [0] * cls.record["count"]

    def test_every_boundary_matches_manifest(self):
        self.assertEqual(sum(len(boundaries) for _, _, boundaries in self.entries), 24)

    def test_cli_fails_on_corrupt_boundary_before_evaluation(self):
        with TemporaryDirectory() as directory:
            temp = Path(directory)
            shutil.copytree(ROOT, temp / "dataset")
            shutil.copy2(ROOT.parent / "verify_dataset.py", temp)
            with (temp / "dataset" / "geometrical.json").open("ab") as boundary:
                boundary.write(b" ")
            run = subprocess.run([sys.executable, str(temp / "verify_dataset.py")],
                                 capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("boundary file checksum mismatch", run.stderr)

    def test_result_gates(self):
        score = self.record["expected_score"]
        check_result("mhd_stable", self.record, score, self.objectives, self.violations)
        changed_objectives = deepcopy(self.objectives)
        changed_objectives[0][0][0] += 0.01
        for candidate, objectives, violations, message in (
            (self.record["published_score"], self.objectives, self.violations, "published reference"),
            (score + 0.01, self.objectives, self.violations, "score did not reproduce"),
            (score, changed_objectives, self.violations, "objective did not reproduce"),
            (score, self.objectives, self.violations[:-1], "missing normalized violation"),
            (score, self.objectives, [0.001, *self.violations[1:]], "nonzero"),
        ):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    check_result("mhd_stable", self.record, candidate, objectives, violations)


if __name__ == "__main__":
    unittest.main()
