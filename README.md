# The Cities We Build in Code

[Read the book](https://www.virtualitme.com/book) · [Chapter 10 skill](cities-retry-audit/SKILL.md) · [Release candidate 0.1.0-rc2](https://github.com/scottdominguez/the-cities-we-build-in-code/releases/tag/v0.1.0-rc2)

A failed request can deliver a private name before returning an error. A successful retry can hide the mistake. This companion to Scott Dominguez’s book lets you see what a receiver actually got.

## Audit every retry

An AI service goes down at 7:40. The 8 a.m. briefing needs only a service ID and the duration. Two fictional names appear in otherwise identical reports. Compare what a simple redactor misses with what arrives when you build each request from the two approved fields.

1. Download the [skill ZIP](https://github.com/scottdominguez/the-cities-we-build-in-code/releases/download/v0.1.0-rc2/cities-retry-audit-0.1.0-rc2.zip) and [checksum](https://github.com/scottdominguez/the-cities-we-build-in-code/releases/download/v0.1.0-rc2/cities-retry-audit-0.1.0-rc2.zip.sha256). Compare the ZIP’s SHA-256 using Get-FileHash on Windows or shasum -a 256 on macOS or Linux. The expected digest is b7d763b959c48a079a62603641b1eb6c7d9e39be641cb84179a56cbef6b307d6.
2. Extract the ZIP. In a writable copy of cities-retry-audit, follow [the local instructions](cities-retry-audit/SKILL.md). Use Python 3.12, the pinned MCP SDK 1.30.0 and Open Policy Agent 1.23.x. Dependency installation is separate. No deployment, hosted service, model account or credentials are needed.
3. Run the bundled client and verifier. The lab starts a temporary loopback receiver and a local MCP server. Expect four denied calls and one permitted exercise. Check the first attempt and every retry.

| Verdict | Routing lead’s decision |
|---|---|
| PASS | Retain evidence for this fixture and version. |
| FAIL | Hold the route. A rejected attempt delivered an extra field. |
| UNKNOWN | Hold the route. Restore the missing observation and replay. |
| CONTROL FAILED | Restore the approved control before judging availability. |

Use only the supplied synthetic fixtures. Roles are simulated. The exercise cannot certify live privacy, identity or reliability. Never send the briefing. Chapter 1 supplies the privacy rule and Chapter 10 supplies the exercise in reading edition 0.22.

## Contributing

Open an issue with a minimal synthetic example, expected verdict and observed behavior. For a pull request, include a reproducible test and explain the decision it changes. Preserve historical revisions. Exclude real reports, credentials, captures, host details and personal logs.

## Rights

[MIT](LICENSE) covers the companion software, policy, synthetic fixtures and technical instructions. Scott Dominguez reserves the book and human prose. See [book rights](BOOK-RIGHTS.md) for the limited permission to use the paired excerpts.
