"""Regression tests for generated configuration templates."""

import pytest

from machineuse.core.config import MachineUseConfig, create_config_template


@pytest.mark.parametrize("mode", ["single_node", "control_plane", "worker_node"])
def test_template_passes_validation(mode, tmp_path):
    path = tmp_path / "config.json"
    create_config_template(mode, path)
    config = MachineUseConfig.from_file(path)
    # Use temporary paths instead of requiring access to /var/lib.
    config.data_dir = str(tmp_path / "data")
    config.containers.base_path = str(tmp_path / "containers")
    assert config.validate() == []
    assert config.deployment_mode.value == mode
    if mode != "single_node":
        assert config.node_id
    if mode == "control_plane":
        assert config.storage.connection_string.startswith("postgresql://")
        assert config.analytics.connection_string.startswith("postgresql://")
