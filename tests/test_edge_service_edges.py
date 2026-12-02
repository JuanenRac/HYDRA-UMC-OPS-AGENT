# =============================================================================
# HYDRA-UMC-OPS-AGENT - tests/test_edge_service_edges.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The operations an edge offers to the control side, with the answers a snapshot can give when it is damaged and every refusal of `deploy` and `rollback`.
A stand-in provides the snapshot; nothing is deployed and no service is touched."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from hydra_umc_ops_agent import edge_service
from hydra_umc_ops_agent.config import TransportConfig
from hydra_umc_ops_agent.incident_transport import TransportError


def handlers(snapshot: Any, **kwargs: Any) -> dict[str, Any]:
    config = kwargs.pop("config", TransportConfig())
    return edge_service.build_handlers("node-a", lambda: snapshot, config, **kwargs)


def refused(call: Any, code: str) -> str:
    with pytest.raises(TransportError) as caught:
        call()
    assert caught.value.code == code
    return caught.value.reason


# --------------------------------------------------------------------------- finding an incident


@pytest.mark.parametrize("snapshot", [{}, {"incidents": None}, {"incidents": "none"}, {"incidents": {}}, {"incidents": [5, "x", None, []]}, {"incidents": [{"incidentId": "i1"}]}])
def test_an_incident_that_is_not_there_or_is_damaged_is_none(snapshot: dict) -> None:
    assert edge_service.find_incident(snapshot, "i1") is None


# --------------------------------------------------------------------------- snapshot, verify, health


def test_the_base_operations_exist_and_deploy_does_not_without_the_switch(tmp_path: Path) -> None:
    offered = handlers({"incidents": []}, projects_root=tmp_path)
    assert sorted(offered) == ["health", "snapshot", "verify"]
    assert offered["snapshot"]({}) == {"incidents": []}


@pytest.mark.parametrize("payload", [{}, {"incidentId": ""}, {"incidentId": 5}, {"incidentId": None}, {"incidentId": ["x"]}])
def test_verify_without_a_usable_incident_id_is_malformed(payload: dict) -> None:
    refused(lambda: handlers({"incidents": []})["verify"](payload), "malformed")


def test_verify_of_an_incident_the_node_does_not_have_names_it() -> None:
    reason = refused(lambda: handlers({"incidents": []})["verify"]({"incidentId": "i9"}), "operation-failed")
    assert "'i9'" in reason


def test_health_comes_from_the_probe_when_there_is_one() -> None:
    probe = lambda: (False, "port closed")  # noqa: E731
    assert handlers({}, health_probe=probe)["health"]({}) == {"node": "node-a", "healthy": False, "detail": "port closed"}


def test_health_without_a_probe_counts_the_critical_incidents() -> None:
    snapshot = {"incidents": [{"severity": "critical"}, {"severity": "warning"}, {"severity": "critical"}, "junk", 5, None]}
    assert handlers(snapshot)["health"]({}) == {"node": "node-a", "healthy": False, "detail": "2 critical incident(s) open"}
    assert handlers({"incidents": [{"severity": "warning"}]})["health"]({})["healthy"] is True
    assert handlers({})["health"]({}) == {"node": "node-a", "healthy": True, "detail": "0 critical incident(s) open"}


@pytest.mark.parametrize("incidents", [None, "none", 5, {"severity": "critical"}])
def test_health_with_a_snapshot_whose_incidents_are_not_a_list_does_not_crash(incidents: Any) -> None:
    result = handlers({"incidents": incidents})["health"]({})
    assert result["healthy"] is True and result["detail"] == "0 critical incident(s) open"


# --------------------------------------------------------------------------- deploy and rollback


def deploying(tmp_path: Path, **config: Any) -> dict[str, Any]:
    return handlers({}, config=TransportConfig(allow_remote_deploy=True, **config), projects_root=tmp_path)


def test_a_remote_deploy_needs_a_root_for_the_projects_as_well_as_the_switch() -> None:
    assert "deploy" not in handlers({}, config=TransportConfig(allow_remote_deploy=True))
    assert "rollback" not in handlers({}, config=TransportConfig(allow_remote_deploy=True))


def test_deploy_without_approvers_is_disabled_and_says_why(tmp_path: Path) -> None:
    reason = refused(lambda: deploying(tmp_path)["deploy"]({"proposal": {}}), "operation-disabled")
    assert "approvers_file" in reason


@pytest.mark.parametrize("payload", [{}, {"proposal": 5}, {"proposal": None}, {"proposal": []}, {"proposal": {"unknown": 1}}])
def test_deploy_with_a_proposal_that_cannot_be_read_is_malformed_and_names_only_the_kind_of_error(tmp_path: Path, payload: dict) -> None:
    approvers = tmp_path / "approvers.json"
    approvers.write_text("{}", encoding="utf-8")
    reason = refused(lambda: deploying(tmp_path, approvers_file=str(approvers))["deploy"](payload), "malformed")
    assert "could not be read" in reason and str(tmp_path) not in reason


def test_deploy_with_approvers_that_are_missing_is_malformed(tmp_path: Path) -> None:
    refused(lambda: deploying(tmp_path, approvers_file=str(tmp_path / "nope.json"))["deploy"]({"proposal": {}}), "malformed")


@pytest.mark.parametrize("project", [None, "", 5, ".", "..", "a/b", "a\\b", "../x", ["x"]])
def test_rollback_with_a_project_name_that_could_leave_the_root_is_malformed(tmp_path: Path, project: Any) -> None:
    refused(lambda: deploying(tmp_path)["rollback"]({"project": project}), "malformed")


def test_rollback_of_a_project_with_nothing_to_go_back_to_fails_by_name(tmp_path: Path) -> None:
    (tmp_path / "PROJ").mkdir()
    reason = refused(lambda: deploying(tmp_path)["rollback"]({"project": "PROJ"}), "operation-failed")
    assert reason


# --------------------------------------------------------------------------- the proposals


def test_the_proposal_operations_exist_only_when_enabled_and_with_a_store(tmp_path: Path) -> None:
    from hydra_umc_ops_agent.config import ProposalsConfig

    off = handlers({}, proposals=ProposalsConfig(), incident_store_path=tmp_path / "store.json")
    assert "proposals" not in off
    on = handlers({}, proposals=ProposalsConfig(enabled=True))
    assert "proposals" not in on


@pytest.mark.parametrize(
    "payload",
    [{}, {"incidentId": "i1"}, {"incidentId": "i1", "decision": "maybe", "by": "me"}, {"incidentId": 5, "decision": "approved", "by": "me"}, {"incidentId": "i1", "decision": "approved", "by": 7}],
)
def test_a_decision_that_is_not_complete_is_malformed(tmp_path: Path, payload: dict) -> None:
    from hydra_umc_ops_agent.config import ProposalsConfig

    offered = handlers({}, proposals=ProposalsConfig(enabled=True), incident_store_path=tmp_path / "store.json")
    refused(lambda: offered["proposal-decide"](payload), "malformed")
