import pytest

from opencode_agent.permissions import PermissionDenied, PermissionPolicy
from opencode_agent.security import CommandSecurity


def test_command_security_flags_destructive_command() -> None:
    assessment = CommandSecurity().assess("rm -rf build")
    assert assessment.risk == "high"


def test_read_only_denies_file_write() -> None:
    with pytest.raises(PermissionDenied):
        PermissionPolicy("read_only").ensure_file_write()


def test_auto_allows_low_risk_command() -> None:
    assessment = CommandSecurity().assess("python3 -m pytest")
    PermissionPolicy("auto").ensure_command(assessment)

