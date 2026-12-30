# Development

Use injectable fake client/credential factories. Tests must prove exact provider request arguments, version extraction, bounded response handling, error sanitization, cancellation, concurrent-close draining, and idempotent shutdown without provider credentials. Keep provider SDK imports lazy so contract tests can execute without cloud configuration.

```bash
python -m pip install -e '.[dev]'
pytest
ruff check src tests
ruff format --check src tests
mypy
python -m build
```

Declare the SDK dependency range tested in CI. Fake clients establish adapter logic only; they do not establish cloud service compatibility or IAM policy correctness.

## Release readiness

CI installs the built wheel and source distribution into separate temporary targets without
resolving dependencies, then verifies imports come from each installed archive. This checks
archive contents, but not installation against independently published dependency releases.

Before publishing a release, verify the exact source revision, dependency set, and built artifacts:

- Require the hosted Python 3.11–3.14 matrix, dependency audit, wheel/source builds, and package
  metadata checks to pass on the candidate commit. Inspect the distributions for the expected
  provider modules and runtime SDK dependency; editable installation alone does not validate them.
- Review the supported `aiobotocore` range against the Secrets Manager request/response fields and
  client lifecycle used by the adapter. Keep SDK compatibility evidence with the declared package
  bounds.
- Preserve fake-backed coverage for name/ARN and version resolution, `SecretString` and
  `SecretBinary` extraction, provider errors with sanitized messages, timeout and concurrency
  bounds, cancellation, active-call draining, and repeated shutdown. These checks cover adapter
  behavior but do not prove AWS IAM or service compatibility.
- Verify default credential-chain and workload identity guidance, least-privilege `GetSecretValue`
  access, `DescribeSecret` behavior where used, bounded request configuration, and shutdown
  ownership. Do not add secret contents to logs, test artifacts, error messages, or release notes.
- Confirm the changelog, supported Python range, package metadata, and alpha status match the
  release candidate. State clearly that fake-backed CI does not validate account policy or live
  AWS behavior.

Live AWS validation is optional and must use a dedicated non-production account and one synthetic
test secret with narrowly scoped permissions. Record service and SDK versions without recording
secret contents.

## Live AWS check

The opt-in live test calls AWS Secrets Manager through the real aiobotocore client. Set
`ORBIT_SECRETS_RUN_LIVE_TESTS=1` and `ORBIT_AWS_SECRETS_TEST_SECRET_ID` to a dedicated synthetic
secret in a non-production account. Credentials come from the standard AWS SDK chain. Optionally
set `ORBIT_AWS_SECRETS_TEST_REGION` and `ORBIT_AWS_SECRETS_TEST_VERSION` to pin the region/version.
The identity needs only `secretsmanager:GetSecretValue` for that secret and `kms:Decrypt` when its
customer-managed key requires it. The check reads twice and asserts version metadata; it never
prints or asserts secret contents. Always close the provider and use an isolated account.
