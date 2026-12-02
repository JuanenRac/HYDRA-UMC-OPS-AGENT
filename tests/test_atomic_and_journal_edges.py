# =============================================================================
# HYDRA-UMC-OPS-AGENT - tests/test_atomic_and_journal_edges.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The durable write and the audit journal when things go wrong: a rename that fails, a lock that another holder keeps, a journal that was cut, edited,
reordered or filled with something that is not an entry. Nothing here touches a real service or the network."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pytest

from hydra_umc_ops_agent import _atomic, audit_journal
from hydra_umc_ops_agent.audit_journal import AuditJournalError

NOW = datetime(2030, 1, 1, tzinfo=timezone.utc)


# --------------------------------------------------------------------------- durable writes


def test_a_write_replaces_the_file_whole_and_leaves_no_temporary(tmp_path: Path) -> None:
    target = tmp_path / "deep" / "er" / "state.json"
    _atomic.atomic_write_text(target, "one")
    _atomic.atomic_write_text(target, "two é")
    assert target.read_text(encoding="utf-8") == "two é"
    assert [p.name for p in target.parent.iterdir()] == ["state.json"]


def test_a_failed_rename_keeps_the_old_content_and_removes_the_temporary(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    target = tmp_path / "state.json"
    _atomic.atomic_write_text(target, "old")

    def refuse(source: str, destination: object) -> None:
        raise PermissionError("denied")

    monkeypatch.setattr(os, "replace", refuse)
    with pytest.raises(PermissionError):
        _atomic.atomic_write_text(target, "new")
    assert target.read_text(encoding="utf-8") == "old"
    assert [p.name for p in tmp_path.iterdir()] == ["state.json"]


def test_a_failure_to_even_remove_the_temporary_does_not_hide_the_first_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_args: object) -> None:
        raise PermissionError("first")

    def cannot_unlink(_path: str) -> None:
        raise OSError("second")

    monkeypatch.setattr(os, "replace", refuse)
    monkeypatch.setattr(os, "unlink", cannot_unlink)
    with pytest.raises(PermissionError, match="first"):
        _atomic.atomic_write_text(tmp_path / "state.json", "x")


def test_a_write_that_is_interrupted_is_cleaned_up_too(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def interrupt(_fd: int) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr(os, "fsync", interrupt)
    with pytest.raises(KeyboardInterrupt):
        _atomic.atomic_write_text(tmp_path / "state.json", "x")
    assert list(tmp_path.iterdir()) == []


# --------------------------------------------------------------------------- the lock


def test_a_second_holder_gives_up_after_the_timeout_and_the_first_is_not_disturbed(tmp_path: Path) -> None:
    target = tmp_path / "state.json"
    with _atomic.exclusive_lock(target):
        with pytest.raises(TimeoutError, match="another process is holding"):
            with _atomic.exclusive_lock(target, timeout_s=0.3):
                pytest.fail("the second holder must not get in")
        # the first holder still holds it
        with pytest.raises(TimeoutError):
            with _atomic.exclusive_lock(target, timeout_s=0.2):
                pytest.fail("still held")


def test_the_lock_is_free_again_after_the_block_even_when_it_raised(tmp_path: Path) -> None:
    target = tmp_path / "state.json"
    with pytest.raises(RuntimeError, match="inside"):
        with _atomic.exclusive_lock(target):
            raise RuntimeError("inside")
    with _atomic.exclusive_lock(target, timeout_s=0.5):
        pass
    assert (tmp_path / "state.json.lock").exists()


def test_a_zero_timeout_still_takes_a_free_lock(tmp_path: Path) -> None:
    with _atomic.exclusive_lock(tmp_path / "a" / "state.json", timeout_s=0):
        assert (tmp_path / "a").is_dir()


# --------------------------------------------------------------------------- the audit journal


def test_events_chain_and_verify_and_secrets_are_redacted(tmp_path: Path) -> None:
    journal = tmp_path / "audit" / "journal.jsonl"
    first = audit_journal.append_event(journal, "approve", {"proposal": "p1"}, now=NOW)
    second = audit_journal.append_event(journal, "apply", {"proposal": "p1", "password": "hunter2-hunter2"}, now=NOW)
    assert (first["seq"], second["seq"]) == (1, 2) and second["prev"] == first["hash"]
    assert "hunter2" not in journal.read_text(encoding="utf-8")
    assert audit_journal.verify_chain(journal) == []
    assert [e["event"] for e in audit_journal.read_events(journal)] == ["approve", "apply"]


def test_a_missing_journal_is_an_empty_intact_chain(tmp_path: Path) -> None:
    assert audit_journal.read_events(tmp_path / "none.jsonl") == []
    assert audit_journal.verify_chain(tmp_path / "none.jsonl") == []


def test_an_edited_removed_or_reordered_entry_is_found(tmp_path: Path) -> None:
    journal = tmp_path / "j.jsonl"
    for number in range(4):
        audit_journal.append_event(journal, f"e{number}", {"n": number}, now=NOW)
    original = journal.read_text(encoding="utf-8").splitlines()

    journal.write_text("\n".join([original[0], original[1].replace('"e1"', '"eX"'), *original[2:]]) + "\n", encoding="utf-8")
    assert any("entry 2" in p and "hash" in p for p in audit_journal.verify_chain(journal))

    journal.write_text("\n".join([original[0], *original[2:]]) + "\n", encoding="utf-8")
    problems = audit_journal.verify_chain(journal)
    assert any("sequence number" in p for p in problems) and any("does not follow" in p for p in problems)

    journal.write_text("\n".join([original[1], original[0], *original[2:]]) + "\n", encoding="utf-8")
    assert audit_journal.verify_chain(journal)

    journal.write_text("\n".join(original[:3]) + "\n", encoding="utf-8")  # a cut at the end is not detectable by the chain alone, and is not a fault of it
    assert audit_journal.verify_chain(journal) == []


@pytest.mark.parametrize("line, message", [("{not json", "not valid JSON"), ("[1, 2]", "not an object"), ('"text"', "not an object"), ("5", "not an object")])
def test_a_line_that_is_not_an_entry_is_named_by_its_number(tmp_path: Path, line: str, message: str) -> None:
    journal = tmp_path / "j.jsonl"
    audit_journal.append_event(journal, "first", {}, now=NOW)
    with journal.open("a", encoding="utf-8") as stream:
        stream.write(line + "\n")
    with pytest.raises(AuditJournalError, match=f"line 2 .*{message}"):
        audit_journal.read_events(journal)
    problems = audit_journal.verify_chain(journal)
    assert len(problems) == 1 and "line 2" in problems[0]


@pytest.mark.parametrize("last", ["{}", '{"hash": "x"}', '{"seq": 1}', '{"hash": "x", "seq": "many"}', "[1]", "{not json"])
def test_an_append_after_a_damaged_last_line_is_refused_and_writes_nothing(tmp_path: Path, last: str) -> None:
    journal = tmp_path / "j.jsonl"
    audit_journal.append_event(journal, "first", {}, now=NOW)
    with journal.open("a", encoding="utf-8") as stream:
        stream.write(last + "\n")
    before = journal.read_text(encoding="utf-8")
    with pytest.raises(AuditJournalError, match="not a valid journal entry"):
        audit_journal.append_event(journal, "next", {}, now=NOW)
    assert journal.read_text(encoding="utf-8") == before


def test_a_journal_that_is_not_text_is_a_named_error(tmp_path: Path) -> None:
    journal = tmp_path / "j.jsonl"
    journal.write_bytes(b"\xff\xfe\x00\x01 not utf-8\n")
    with pytest.raises(AuditJournalError, match="could not read the audit journal"):
        audit_journal.read_events(journal)
    with pytest.raises(AuditJournalError, match="could not read the audit journal"):
        audit_journal.append_event(journal, "x", {}, now=NOW)
    assert "could not read" in audit_journal.verify_chain(journal)[0]


def test_a_journal_path_that_is_a_folder_is_a_named_error(tmp_path: Path) -> None:
    folder = tmp_path / "journal"
    folder.mkdir()
    with pytest.raises(AuditJournalError):
        audit_journal.append_event(folder, "x", {}, now=NOW)


def test_no_login_name_does_not_lose_the_record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def no_user() -> str:
        raise OSError("no login")

    monkeypatch.setattr(audit_journal.getpass, "getuser", no_user)
    entry = audit_journal.append_event(tmp_path / "j.jsonl", "x", {}, now=NOW)
    assert entry["user"] == "unknown"


def test_blank_lines_between_entries_are_ignored_and_the_chain_continues(tmp_path: Path) -> None:
    journal = tmp_path / "j.jsonl"
    audit_journal.append_event(journal, "a", {}, now=NOW)
    with journal.open("a", encoding="utf-8") as stream:
        stream.write("\n   \n")
    second = audit_journal.append_event(journal, "b", {}, now=NOW)
    assert second["seq"] == 2 and audit_journal.verify_chain(journal) == []
    assert json.loads(journal.read_text(encoding="utf-8").splitlines()[-1])["event"] == "b"
