"""Opt-in AWS Secrets Manager checks using a dedicated non-production secret."""

from __future__ import annotations

import os

import pytest
from orbit_secrets import SecretReference

from orbit_secrets_aws import AWSSecretsConfig, AWSSecretsProvider

_ENABLED = os.environ.get("ORBIT_SECRETS_RUN_LIVE_TESTS") == "1"
_SECRET_ID = os.environ.get("ORBIT_AWS_SECRETS_TEST_SECRET_ID")
_REGION = os.environ.get("ORBIT_AWS_SECRETS_TEST_REGION")
_VERSION = os.environ.get("ORBIT_AWS_SECRETS_TEST_VERSION")


@pytest.mark.skipif(
    not _ENABLED or not _SECRET_ID,
    reason="requires explicit opt-in and a dedicated AWS test secret",
)
async def test_live_secret_manager_resolve_and_refresh() -> None:
    """Read the configured secret twice through the real AWS SDK and return no payload."""
    provider = AWSSecretsProvider(AWSSecretsConfig(region_name=_REGION))
    reference = SecretReference(name=_SECRET_ID or "", version=_VERSION)
    try:
        first = await provider.resolve(reference)
        second = await provider.refresh(reference)
        assert first.version
        assert second.version
        if _VERSION is not None:
            assert first.version == _VERSION
            assert second.version == _VERSION
    finally:
        await provider.aclose()
