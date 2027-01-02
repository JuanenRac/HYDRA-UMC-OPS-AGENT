"""Tests of what keeps a deploy, a diagnosis and the records honest.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
GPL-3.0-or-later - see LICENSE
"""
from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hydra_umc_ops_agent import canary_deploy, cli  # noqa: E402
from hydra_umc_ops_agent.audit_journal import append_event, verify_chain  # noqa: E402
from hydra_umc_ops_agent.config import ExternalAiConfig, parse_config  # noqa: E402
from hydra_umc_ops_agent.diagnosis import mask_identifiers  # noqa: E402
from hydra_umc_ops_agent.diff_policy import is_protected_path  # noqa: E402
from hydra_umc_ops_agent.evidence_bundle import tail_lines  # noqa: E402


class MaskingTests(unittest.TestCase):
    def test_addresses_hosts_and_folders_are_masked(self):
        text = "GET http://user:x@cm5-cell:8080/health from 192.168.0.180 and fe80::1:2:3 at /opt/hydra-umc/server/app.py on printer.local (cm5-01)"
        masked = mask_identifiers(text, ("cm5-01",))
        for secret in ("cm5-cell", "192.168.0.180", "fe80", "/opt/hydra-umc", "printer.local", "cm5-01"):
            self.assertNotIn(secret, masked)
        self.assertIn("app.py", masked)
        self.assertIn("/health", masked)

    def test_a_time_of_day_is_left_alone(self):
        self.assertEqual(mask_identifiers("at 12:30:05"), "at 12:30:05")


class SendingTests(unittest.TestCase):
    def test_the_section_is_read_and_defaults_to_asking_and_masking(self):
        self.assertEqual(parse_config({}).external_ai, ExternalAiConfig(allow=True, mask_identifiers=True))
        self.assertFalse(parse_config({"external_ai": {"allow": False}}).external_ai.allow)

    def _diagnose(self, directory: Path, *extra: str, config: dict | None = None) -> tuple[int, mock.MagicMock]:
        snapshot = directory / "snapshot.json"
        with redirect_stdout(io.StringIO()):
            cli.main(["edge", "collect", "--node-name", "cm5-test", "--projects-root", str(directory),
                      "--http-health-url", "http://127.0.0.1:1/x", "--out", str(snapshot)])
        incident_id = json.loads(snapshot.read_text(encoding="utf-8"))["incidents"][0]["incidentId"]
        settings = directory / "config.json"
        settings.write_text(json.dumps(config or {}), encoding="utf-8")
        with mock.patch.object(cli, "diagnose_incident") as sent, mock.patch.object(sys, "stdin", io.StringIO("")):
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = cli.main(["control", "diagnose", str(snapshot), "--incident-id", incident_id, "--config", str(settings), *extra])
        return code, sent

    def test_nothing_is_sent_without_a_yes(self):
        with tempfile.TemporaryDirectory() as directory:
            code, sent = self._diagnose(Path(directory))
        self.assertEqual(code, 1)
        sent.assert_not_called()

    def test_nothing_is_sent_when_forbidden_even_with_yes(self):
        with tempfile.TemporaryDirectory() as directory:
            code, sent = self._diagnose(Path(directory), "--yes", config={"external_ai": {"allow": False}})
        self.assertEqual(code, 1)
        sent.assert_not_called()


class RecordTests(unittest.TestCase):
    def test_a_half_written_last_line_is_set_aside(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = Path(directory) / "audit.jsonl"
            append_event(journal, "one", {})
            with journal.open("a", encoding="utf-8") as stream:
                stream.write('{"seq": 2, "ev')
            append_event(journal, "two", {})
            self.assertEqual(verify_chain(journal), [])
            self.assertTrue((Path(directory) / "audit.jsonl.broken").is_file())

    def test_a_private_key_cut_by_the_tail_is_not_shown(self):
        body = [f"bm90IGEgcmVhbCBrZXkgbGluZSBudW1iZXIg{n}" for n in range(6)]
        edge = "-----{} PRIVATE " + "KEY-----"
        log = "\n".join([edge.format("BEGIN"), *body, edge.format("END")])
        shown = "\n".join(tail_lines(log, 5))
        for line in body:
            self.assertNotIn(line, shown)

    def test_the_files_that_judge_a_change_are_protected(self):
        for path in ("package.json", "a/pyproject.toml", "conftest.py", "Cargo.toml"):
            self.assertTrue(is_protected_path(path), path)

    def test_what_is_signed_cannot_hide_a_line(self):
        shown = cli._visible("+ok\x1b[2K\r+hidden\n")
        self.assertNotIn("\x1b", shown)
        self.assertNotIn("\r", shown)


class CarryOverTests(unittest.TestCase):
    def test_data_in_a_deeper_build_folder_moves_to_the_new_version(self):
        with tempfile.TemporaryDirectory() as directory:
            live, staging = Path(directory) / "live", Path(directory) / "staging"
            for relative in ("data/build/f.txt", "build/out.o", "a/node_modules/x.js"):
                (live / relative).parent.mkdir(parents=True, exist_ok=True)
                (live / relative).write_text("x", encoding="utf-8")
            staging.mkdir()
            names = ["data/build/f.txt", "build/out.o", "a/node_modules/x.js"]
            with mock.patch.object(canary_deploy, "_real_untracked_paths", return_value=names):
                canary_deploy._carry_over_local_data(live, staging)
            self.assertTrue((staging / "data/build/f.txt").is_file())
            self.assertFalse((staging / "build").exists())
            self.assertFalse((staging / "a").exists())


class BrokenConfigurationTests(unittest.TestCase):
    def test_every_command_stops_on_a_configuration_that_cannot_be_read(self):
        with tempfile.TemporaryDirectory() as directory:
            settings = Path(directory) / "config.json"
            settings.write_text("{ not json", encoding="utf-8")
            with mock.patch.dict("os.environ", {cli.CONFIG_ENV: str(settings)}), redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["control", "show", str(Path(directory) / "none.json")]), 1)


if __name__ == "__main__":
    unittest.main()
