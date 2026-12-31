# =============================================================================
# HYDRA-UMC-OPS-AGENT - tests/test_service_deploys.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Deploys and rollbacks of a checkout that a service runs from, against a real
local git repository; only systemd and the health address are replaced."""
import sys
from pathlib import Path

import pytest

from hydra_umc_ops_agent import canary_deploy
from hydra_umc_ops_agent.canary_deploy import CanaryDeployError, ServiceControlError, deploy_canary, rollback_deploy
from hydra_umc_ops_agent.incident_transport import RemoteNode, TransportError
from hydra_umc_ops_agent.inventory import HttpHealthResult
from test_canary_deploy import APPROVERS, _GOOD_DIFF, _make_approved_proposal, _make_live_repo
from test_incident_transport import REGISTRY


class Services:
    def __init__(self):
        self.calls: list[str] = []

    def __call__(self, action, unit, cwd):
        self.calls.append(action)
        return 0, "active"


@pytest.fixture
def services(monkeypatch):
    fake = Services()
    monkeypatch.setattr(canary_deploy, "_systemctl", fake)
    monkeypatch.setattr(canary_deploy, "_unit_paths", lambda unit, cwd: [], raising=False)
    return fake


def _health(monkeypatch, healthy: bool):
    monkeypatch.setattr(canary_deploy, "check_http_health",
                        lambda url, timeout_s=5.0: HttpHealthResult(url=url, reachable=healthy, status_code=200 if healthy else 503, detail="HTTP"))


def _deploy(live: Path, **options):
    return deploy_canary(_make_approved_proposal(_GOOD_DIFF), live_root=live, approvers=APPROVERS,
                         build_test_command=[sys.executable, "check.py"], service_unit="demo.service", **options)


def test_a_unit_that_runs_from_elsewhere_is_refused_before_anything_changes(tmp_path: Path, monkeypatch, services):
    live = _make_live_repo(tmp_path)
    monkeypatch.setattr(canary_deploy, "_unit_paths", lambda unit, cwd: ["/opt/demo", "/opt/demo/venv/bin/demo"], raising=False)
    with pytest.raises(ServiceControlError, match="does not run from"):
        _deploy(live)
    assert services.calls == []
    assert '"retries": 0' in (live / "config.json").read_text(encoding="utf-8")


def test_the_unit_paths_come_from_systemd(tmp_path: Path, monkeypatch):
    shown = "WorkingDirectory=-/opt/demo\nExecStart={ path=/opt/demo/venv/bin/python ; argv[]=/opt/demo/venv/bin/python /opt/demo/main.py ; ignore_errors=no }\n"
    monkeypatch.setattr(canary_deploy, "_run", lambda args, cwd, timeout_s=60.0, env=None: (0, shown))
    paths = canary_deploy._unit_paths("demo.service", tmp_path)
    assert "/opt/demo" in paths and "/opt/demo/main.py" in paths


def test_going_back_stops_the_failed_version_first(tmp_path: Path, monkeypatch, services):
    live = _make_live_repo(tmp_path)
    _health(monkeypatch, False)
    result = _deploy(live, health_url="http://127.0.0.1:1/health", health_timeout_s=0.0)
    assert not result.promoted
    assert services.calls == ["stop", "start", "stop", "start"]
    assert "NOT HEALTHY" in result.detail
    assert '"retries": 0' in (live / "config.json").read_text(encoding="utf-8")


def test_a_disk_error_during_the_swap_leaves_the_folder_and_the_service(tmp_path: Path, monkeypatch, services):
    live = _make_live_repo(tmp_path)

    class BrokenJournal:
        def __init__(self, path):
            pass

        def begin(self, *args, **kwargs):
            return type("Record", (), {"promotion_id": "p"})()

        def advance(self, *args):
            raise OSError(28, "No space left on device")

        def complete(self, *args):
            pass

    monkeypatch.setattr(canary_deploy, "_HAS_PROMOTION_JOURNAL", True)
    monkeypatch.setattr(canary_deploy, "PromotionJournal", BrokenJournal, raising=False)
    monkeypatch.setattr(canary_deploy, "PromotionPhase", type("Phase", (), {"BACKED_UP": 1, "PROMOTED": 2}), raising=False)
    with pytest.raises(CanaryDeployError, match="No space left"):
        _deploy(live)
    assert services.calls == ["stop", "start"]
    assert '"retries": 0' in (live / "config.json").read_text(encoding="utf-8")


def _with_backup(tmp_path: Path) -> tuple[Path, Path]:
    live = tmp_path / "live-project"
    live.mkdir()
    (live / "version").write_text("new", encoding="utf-8")
    backup = tmp_path / "live-project.backup-0a1b2c3d"
    backup.mkdir()
    (backup / "version").write_text("old", encoding="utf-8")
    return live, backup


def test_a_rollback_restarts_the_service(tmp_path: Path, services):
    live, _ = _with_backup(tmp_path)
    rollback_deploy(live, service_unit="demo.service", health_timeout_s=0.0)
    assert services.calls[:2] == ["stop", "start"]
    assert (live / "version").read_text(encoding="utf-8") == "old"


def test_a_rollback_that_cannot_finish_keeps_the_current_folder(tmp_path: Path, monkeypatch, services):
    live, backup = _with_backup(tmp_path)
    real = Path.rename

    def rename(self, target):
        if self == backup:
            raise OSError(13, "Permission denied")
        return real(self, target)

    monkeypatch.setattr(Path, "rename", rename)
    with pytest.raises(CanaryDeployError, match="could not roll back"):
        rollback_deploy(live)
    assert (live / "version").read_text(encoding="utf-8") == "new"


def test_a_deploy_on_another_node_is_not_cut_at_the_short_time_limit():
    seen: list[float] = []

    def opener(request, timeout):
        seen.append(timeout)
        raise OSError("not reachable")

    node = RemoteNode("cm5-a", "http://cm5-a", "control", REGISTRY, opener=opener)
    for operation in ("status", "deploy", "rollback"):
        with pytest.raises(TransportError):
            node.request(operation)
    assert seen[0] < 60 and seen[1] >= 600 and seen[2] >= 600
