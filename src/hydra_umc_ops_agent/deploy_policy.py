# =============================================================================
# HYDRA-UMC-OPS-AGENT - src/hydra_umc_ops_agent/deploy_policy.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The policy file of the canary deploy: which commands may run for which project.

A signed approval says WHAT change is allowed; it does not say which program runs
on the device to check it. Without a policy, whoever holds a valid approval picks
the command. The policy closes that: for each project it lists the build-test
commands that may run (compared word by word with the command given) and,
optionally, the paths a diff may touch. Whatever is not listed is denied, and a
missing or broken policy denies everything.

    {
      "projects": {
        "HYDRA-UMC-SERVER": {
          "build_test_commands": [["bash", "build-test.sh"]],
          "allowed_paths": ["src/*", "tests/*", "docs/*"]
        }
      }
    }

Optional per project: `environment` (names and values set for the check of that project only, for example
`{"ALLOW_LOCAL_BUILD": "1"}` so that a compiled project is built on the device), `test_command` (run after the build-test
command; the change is promoted only when it passes) and `run_tests` (`false` runs no tests). A Python project without a
`test_command` has the tests of its `tests/` folder run all the same.

`allowed_paths` is optional: a project without it accepts any path the diff may
legitimately touch (the paths that decide how a change is checked are refused
separately, unless the approval allows them). Patterns are shell-style (`*`
also crosses folders).
"""
from __future__ import annotations

import fnmatch
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

DEFAULT_POLICY_FILE = "/etc/hydra-umc/ops-agent-policy.json"
POLICY_ENV = "OPS_AGENT_POLICY"
_VARIABLE_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
# the private home of a check is not the operator's to move
_RESERVED_VARIABLES = {"HOME", "USERPROFILE"}


class DeployPolicyError(Exception):
    """The policy file is missing or malformed, or the deploy asked for something it does not list."""


@dataclass(frozen=True)
class ProjectPolicy:
    build_test_commands: tuple[tuple[str, ...], ...]
    allowed_paths: tuple[str, ...] | None = None
    protected_paths: tuple[str, ...] = ()  # added to the fixed list of diff_policy.py, never instead of it
    environment: tuple[tuple[str, str], ...] = ()
    test_command: tuple[str, ...] | None = None
    run_tests: bool = True


@dataclass(frozen=True)
class DeployPolicy:
    projects: dict[str, ProjectPolicy] = field(default_factory=dict)

    def protected_for(self, project_name: str) -> tuple[str, ...]:
        project = self.projects.get(project_name)
        return project.protected_paths if project is not None else ()

    def check(self, project_name: str, build_test_command: Sequence[str], touched_paths: Sequence[str] = ()) -> None:
        """Raises DeployPolicyError unless the project is listed, the command is one of its commands and every path is allowed."""
        project = self.projects.get(project_name)
        if project is None:
            raise DeployPolicyError(f"the deploy policy does not list project {project_name!r} - nothing is allowed for it")
        if tuple(build_test_command) not in project.build_test_commands:
            raise DeployPolicyError(
                f"the command {' '.join(build_test_command)!r} is not one of the build-test commands the deploy policy lists for {project_name}"
            )
        if project.allowed_paths is not None:
            outside = [path for path in touched_paths if not any(fnmatch.fnmatchcase(path, pattern) for pattern in project.allowed_paths)]
            if outside:
                preview = ", ".join(outside[:5]) + (f" (+{len(outside) - 5} more)" if len(outside) > 5 else "")
                raise DeployPolicyError(f"the diff touches path(s) the deploy policy does not allow for {project_name}: {preview}")


def parse_policy(raw: object) -> DeployPolicy:
    """Builds the policy from the decoded file. Anything malformed raises: a half-read policy must not allow half a deploy."""
    projects_raw = raw.get("projects") if isinstance(raw, dict) else None
    if not isinstance(projects_raw, dict):
        raise DeployPolicyError('the policy must be an object with a "projects" object')
    projects: dict[str, ProjectPolicy] = {}
    for name, entry in projects_raw.items():
        if not isinstance(name, str) or not name or not isinstance(entry, dict):
            raise DeployPolicyError(f"the policy entry for {name!r} must be an object")
        commands_raw = entry.get("build_test_commands")
        if not isinstance(commands_raw, list) or not commands_raw:
            raise DeployPolicyError(f"{name}: build_test_commands must be a non-empty list of commands")
        commands: list[tuple[str, ...]] = []
        for command in commands_raw:
            if not isinstance(command, list) or not command or not all(isinstance(part, str) and part for part in command):
                raise DeployPolicyError(f"{name}: every build-test command must be a non-empty list of non-empty strings")
            commands.append(tuple(command))
        paths_raw = entry.get("allowed_paths")
        allowed: tuple[str, ...] | None = None
        if paths_raw is not None:
            if not isinstance(paths_raw, list) or not all(isinstance(part, str) and part for part in paths_raw):
                raise DeployPolicyError(f"{name}: allowed_paths must be a list of non-empty strings")
            allowed = tuple(paths_raw)
        extra_raw = entry.get("protected_paths", [])
        if not isinstance(extra_raw, list) or not all(isinstance(part, str) and part for part in extra_raw):
            raise DeployPolicyError(f"{name}: protected_paths must be a list of non-empty strings")
        variables = entry.get("environment", {})
        if not isinstance(variables, dict) or not all(
            isinstance(key, str) and _VARIABLE_NAME.match(key) and key.upper() not in _RESERVED_VARIABLES and isinstance(value, str) and "\0" not in value
            for key, value in variables.items()
        ):
            raise DeployPolicyError(f"{name}: environment must be an object of variable names and texts (HOME and USERPROFILE cannot be set)")
        test_raw = entry.get("test_command")
        if test_raw is not None and (not isinstance(test_raw, list) or not test_raw or not all(isinstance(part, str) and part for part in test_raw)):
            raise DeployPolicyError(f"{name}: test_command must be a non-empty list of non-empty strings")
        run_tests = entry.get("run_tests", True)
        if not isinstance(run_tests, bool):
            raise DeployPolicyError(f"{name}: run_tests must be true or false")
        projects[name] = ProjectPolicy(
            build_test_commands=tuple(commands), allowed_paths=allowed, protected_paths=tuple(extra_raw), environment=tuple(variables.items()),
            test_command=None if test_raw is None else tuple(test_raw), run_tests=run_tests,
        )
    return DeployPolicy(projects=projects)


def load_policy(path: Path) -> DeployPolicy:
    """Reads the policy file; a missing, unreadable or malformed file raises (the deploy is then refused)."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise DeployPolicyError(f"cannot read the deploy policy {path}: {exc.__class__.__name__} - nothing is allowed without it") from exc
    except ValueError as exc:
        raise DeployPolicyError(f"the deploy policy {path} is not valid JSON - nothing is allowed without it") from exc
    return parse_policy(raw)
