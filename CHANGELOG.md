# Changelog

## Unreleased

- Add an opt-in live Secrets Manager read check using the real AWS SDK and a dedicated test secret.

- Document the minimum Secrets Manager and conditional KMS read permissions for the workload identity.
- Map Secrets Manager `InvalidRequestException` to a sanitized `invalid-request` operation error.
- Verify wheel and source distribution installation and imports in CI.

## 0.1.0a1

- Add the initial asynchronous Orbit Secrets provider adapter.
- Document the supported Python range and correct the AWS client cleanup description.
