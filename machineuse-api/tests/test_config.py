"""Regression coverage for explicit JSON configuration loading."""

import json

import pytest

from machineuse.core.config import ConfigError, MachineUseConfig, load_config
from machineuse.cli.main import main


@pytest.mark.parametrize(
    ("contents", "problem"),
    [
        ("{", "Expecting"),
        ("[]", "configuration must be a JSON object"),
        ('{"mystery": true}', "mystery"),
        ('{"storage": {"unknown": 1}}', "unknown"),
        ('{"api": []}', "api must be a JSON object"),
        ('{"deployment_mode": "invalid"}', "deployment_mode"),
        ('{"storage": {"backend": "invalid"}}', "storage.backend"),
        ('{"analytics": {"backend": "invalid"}}', "analytics.backend"),
    ],
)
def test_invalid_config_reports_path_and_problem(tmp_path, contents, problem):
    path = tmp_path / "settings.json"
    path.write_text(contents, encoding="utf-8")
    with pytest.raises(ConfigError) as error:
        load_config(str(path))
    assert str(path) in str(error.value)
    assert problem in str(error.value)


def test_explicit_missing_file_fails_validation(tmp_path, capsys):
    path = tmp_path / "missing.json"
    with pytest.raises(ConfigError, match="missing.json"):
        load_config(str(path))
    with pytest.raises(SystemExit) as error:
        main(["config", "validate", str(path)])
    assert error.value.code == 1
    assert str(path) in capsys.readouterr().out


def test_valid_config_round_trip(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"api": {"port": 9876}}), encoding="utf-8")
    original = MachineUseConfig.from_file(path)
    original.to_file(path)
    assert MachineUseConfig.from_file(path) == original
    assert original.api.port == 9876
    assert original.containers == MachineUseConfig().containers
