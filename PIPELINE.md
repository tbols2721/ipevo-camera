# Build, test, security and deployment pipeline

## Scope

IPEVO Camera. Local stdio MCP plugin for explicit camera choice, single-shot JPEG and supported V4L2 controls. CI tests synthetic GStreamer capture and mocked device discovery/control rollback.

Source of truth: [workflow](.github/workflows/check.yml), [README](README.md) and [agent guidance](AGENTS.md). Commands below are for a disposable development checkout unless marked as an approved user deployment.

## Triggers and checks

The workflow runs on every push, pull request, and manual workflow dispatch. `tests` (Ubuntu 24.04, 10 min): checkout, secret scan, SARIF gate self-test, install system Python/GObject/GStreamer fixture dependencies, `/usr/bin/python3 -m unittest -v`. `static` / `CodeQL source analysis` (Ubuntu 24.04, 30 min): Python no-build security-extended analysis, local SARIF gate.

The default branch is `main`. GitHub's active Verified merge checks ruleset requires an up-to-date PR with `tests`, `CodeQL source analysis` successful and resolved review threads. Default branch deletion and non-fast-forward updates are blocked. The immutable version-tag ruleset blocks updates and deletion of tags matching `v*`, `rust-v*` and numeric-leading names. These rules have no bypass actors. Use the normal PR workflow; do not force-push or bypass a check.

## Prerequisites and local verification

Git, Bash, curl, tar, sha256sum; the CI system packages are `python3 python3-gi gir1.2-gstreamer-1.0 gir1.2-gst-plugins-base-1.0 gstreamer1.0-plugins-base gstreamer1.0-plugins-good gir1.2-gdkpixbuf-2.0`. Use `/usr/bin/python3` rather than assuming a venv can see GI bindings. Production needs an accessible supported capture node and Codex plugin support; see [README.md](README.md) and [PRIVACY.md](PRIVACY.md).

Use an isolated checkout at the reviewed commit, not the installed checkout. Install missing CI dependencies only in a disposable development environment, not on an active owner device. These checks are hardware-free; never run setup or live control commands as tests.

```bash
bash .github/ci/secret-scan.sh
python3 .github/ci/test-sarif.py
/usr/bin/python3 -m unittest -v
```

## What the checks establish

`bash .github/ci/secret-scan.sh` downloads Gitleaks 8.30.1 over HTTPS into a temporary directory, verifies its pinned SHA-256, scans the committed `git archive HEAD` snapshot with built-in rules and 100% redaction, then removes the temporary directory. It does not scan all Git history, ignored files or submodule contents. Never paste secret scanner output or add suppressions to clear a finding.

`CodeQL source analysis` initializes the pinned CodeQL Action with `security-extended`, `CODEQL_ACTION_DIFF_INFORMED_QUERIES=false`, and scans the full configured source scope. SARIF stays in the runner's temporary directory; upload and database upload are disabled. The gate in `.github/ci/check-sarif.py` rejects high severity (security severity ≥ 7.0), effective error-level findings, and invalid/unresolved scanner results. `test-sarif.py` tests the gate. No rule suppression or threshold reduction is a valid way to clear failure.

Synthetic GStreamer source and fake hardware controls exercise capture and failure recovery. No physical camera, image capture, hardware control, external inference or network camera stream is tested. This workflow has no separate resolved pip graph or OS-package vulnerability audit.

## Release and deployment

No repo-configured Actions secret is referenced in these workflows. Job permissions are `contents: read`; checkout does not persist credentials. The workflows fetch public CI tools and, where specified, runner packages. No release or deploy job, signing secret, publish credential, uploaded binary, or remote update is declared. Repository secret existence outside workflow references is not asserted.

A main merge updates source only. Use the documented local Codex plugin registration and reload/new session so the stdio server is loaded; no public marketplace publication or agent camera action follows automatically. Check that diagnostics remain on stderr. The real camera requires explicit device/operation authorization; never call `server.py --capture` as CI verification.

## Failure handling and rollback

Inspect the failed job and its exact commit in Actions, fix the underlying issue on a branch, then rerun the full required checks. Scanner failures or missing output are not a pass; review any credential exposure outside logs and revoke compromised credentials if confirmed. Investigate GStreamer missing-dependency and permission failures in the test environment separately from a real busy camera. Keep the fake-control rollback checks intact. On an authorized device, stop the server and remove the client plugin registration according to README; saved photos remain until the owner removes them. No image, camera identifiers or private output should enter Git. Revert source through a PR.

## Evidence and limits

Review the exact PR and main workflow runs when releasing or deploying. Green automation establishes only the checks described above, not a working installed device. No real hardware access, live service modification or private test data is required for this pipeline. This page describes the checked-in workflows and rules as reviewed on 2027-01-01; update it with changes to those contracts.
