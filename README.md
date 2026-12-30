# AWS Secrets Manager for Orbit Secrets

`orbit-secrets-aws` implements the provider-neutral async `SecretProvider` contract from `orbit-secrets`. It owns the aiobotocore Secrets Manager client, provider-specific identity, finite request timeout, bounded concurrency, safe error mapping, and client cleanup.

**Status:** pre-stable. The adapter uses provider SDK clients behind the documented boundary; default contract tests do not require provider credentials. Live-provider behavior remains owner verification.

## Install

Install this adapter and `orbit-secrets` from the package sources configured for your application.

## Resolve and refresh

```python
from orbit_secrets import SecretReference
from orbit_secrets_aws import AWSSecretsConfig, AWSSecretsProvider

provider = AWSSecretsProvider(AWSSecretsConfig())
try:
    current = await provider.resolve(SecretReference(name="orders/database"))
    password = current.reveal_text()
    # Use the value only for the immediate credential handoff.
    newest = await provider.refresh(SecretReference(name="..."))
finally:
    await provider.aclose()
```

SecretId is an AWS secret name or ARN; an explicit version is a VersionId. The provider returns SecretString as UTF-8 bytes or SecretBinary bytes and records VersionId.

## Identity and safety

Use AWS standard credential chain, IAM roles, or workload identity. Grant the runtime identity `secretsmanager:GetSecretValue` only for the secrets it needs to read. If a secret uses a customer-managed KMS key, the identity also needs `kms:Decrypt` for that key. Do not pass long-lived credentials in source, CLI arguments, or application config. Requests have finite timeout and concurrency bounds. The adapter never caches resolved secret values, follows provider identity fallback only as defined by the official SDK, and never includes raw SDK messages, request bodies, or secret values in Orbit exceptions. Cancellation propagates.

`aclose()` stops new requests, drains active calls, and closes the client. Register application shutdown to await it. Never log the returned value. Python cannot guarantee secret-memory zeroization.

## Verification

```bash
python -m pip install -e '.[dev]'
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m build
```

An opt-in live check uses the real AWS SDK when `ORBIT_SECRETS_RUN_LIVE_TESTS=1` and `ORBIT_AWS_SECRETS_TEST_SECRET_ID` point to a dedicated synthetic secret. See the development guide for permissions and optional version/region settings. It reads version metadata only and never prints the payload.

## Documentation

Read [architecture](docs/architecture/overview.md), [operations](docs/operations/README.md), [security](docs/security/overview.md), and [development](docs/development/README.md). Licensed under Apache-2.0.
