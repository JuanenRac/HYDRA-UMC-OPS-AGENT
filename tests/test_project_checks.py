# =============================================================================
# HYDRA-UMC-OPS-AGENT - tests/test_project_checks.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""What the deploy policy may add to the check of one project: variables, and the tests that really run."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

from hydra_umc_ops_agent.canary_deploy import _run_project_tests, build_environment, deploy_canary
from hydra_umc_ops_agent.deploy_policy import DeployPolicyError, ProjectPolicy, parse_policy

from _approvals import APPROVERS
from test_canary_deploy import _GOOD_DIFF, _make_approved_proposal, _make_live_repo

BUILD = [sys.executable, "-c", "pass"]


def project(**extra: object) -> ProjectPolicy:
    return parse_policy({"projects": {"p": {"build_test_commands": [BUILD], **extra}}}).projects["p"]


def run_tests(checkout: Path, policy: ProjectPolicy, stack: str = "python") -> tuple[int, str]:
    return _run_project_tests(checkout, policy, stack, build_environment(checkout), 120.0)


class ProjectTestsRunTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.checkout = Path(folder.name)
        (self.checkout / "src").mkdir()
        (self.checkout / "src" / "widget.py").write_text("VALUE = 1\n", encoding="utf-8")

    def write_test(self, expected: int) -> None:
        (self.checkout / "tests").mkdir()
        (self.checkout / "tests" / "test_widget.py").write_text(
            f"import unittest\nimport widget\n\n\nclass T(unittest.TestCase):\n    def test_value(self):\n        self.assertEqual(widget.VALUE, {expected})\n", encoding="utf-8"
        )

    def test_a_python_project_has_its_tests_run(self) -> None:
        self.write_test(2)
        code, output = run_tests(self.checkout, project())
        self.assertNotEqual(code, 0)
        self.assertIn("unittest", output)

    def test_a_python_project_whose_tests_pass_goes_on(self) -> None:
        self.write_test(1)
        self.assertEqual(run_tests(self.checkout, project())[0], 0)

    def test_a_python_project_without_tests_is_refused_unless_the_policy_says_so(self) -> None:
        self.assertNotEqual(run_tests(self.checkout, project())[0], 0)
        self.assertEqual(run_tests(self.checkout, project(run_tests=False)), (0, ""))
        self.assertEqual(run_tests(self.checkout, project(), stack="node"), (0, ""))

    def test_the_test_command_of_the_policy_runs_for_any_stack(self) -> None:
        self.assertEqual(run_tests(self.checkout, project(test_command=[sys.executable, "-c", "raise SystemExit(3)"]), stack="rust")[0], 3)

    def test_a_malformed_key_denies_everything(self) -> None:
        for bad in ({"environment": ["A"]}, {"environment": {"HOME": "/"}}, {"environment": {"A B": "1"}}, {"environment": {"A": 1}}, {"test_command": []}, {"run_tests": "no"}):
            with self.subTest(bad=bad), self.assertRaises(DeployPolicyError):
                project(**bad)


class DeployWithProjectChecksTests(unittest.TestCase):
    def test_the_variables_reach_the_check_and_a_failing_test_stops_the_deploy(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            live_root = _make_live_repo(Path(folder))
            proposal = _make_approved_proposal(_GOOD_DIFF)
            check = [sys.executable, "-c", "import os; raise SystemExit(0 if os.environ.get('ALLOW_LOCAL_BUILD') == '1' else 7)"]
            policy = parse_policy({"projects": {proposal.project_name: {
                "build_test_commands": [check], "environment": {"ALLOW_LOCAL_BUILD": "1"}, "test_command": [sys.executable, "-c", "raise SystemExit(9)"],
            }}})
            result = deploy_canary(proposal, live_root=live_root, approvers=APPROVERS, build_test_command=check, policy=policy)
            self.assertFalse(result.promoted)
            self.assertIn("the tests of the project failed (exit 9)", result.detail)


if __name__ == "__main__":
    unittest.main()
