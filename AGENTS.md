# Sentinel Automation

This repository validates Sentinel AUSTRAC QA with Python 3.13, the Playwright Sync API, pytest, pytest-playwright, pytest-xdist, and pytest-html. Use the PyCharm SDK configured for the project’s `.venv`.

## Architecture

- `pages/` holds Playwright page objects, including module-specific objects under `pages/onboarding/`, `pages/profiles/`, `pages/settings/`, `pages/forms/`, and `pages/screening/`.
- `tests/ui/` contains module and regression tests. `tests/happy_path/` holds serial workflows with their own QA guards. Root `conftest.py` supplies shared configuration and collection rules. Subdirectory conftests supply module fixtures.
- `config/settings.py` loads the configured URL and timeouts after dotenv has been loaded. `config/execution_defaults.py` supplies QA-only defaults. The local `.env` remains private. Review `.env.example` and the test fixture before choosing QA data or enabling writes.
- `run_critical_release.py` and `critical_release_manifest.json` define the separate release gate. The supervisor runner pins exact Chromium pytest node IDs in `supervisor_demo_manifest.json`.

## Execution

Run from the repository root in PowerShell.

```powershell
.\.venv\Scripts\python.exe run_supervisor_demo.py --preview
.\.venv\Scripts\python.exe run_supervisor_demo.py --headless --workers 0
.\.venv\Scripts\python.exe run_supervisor_demo.py --headed --workers 1
.\.venv\Scripts\python.exe run_supervisor_demo.py --camera-only --preview
.\.venv\Scripts\python.exe -m pytest tests --collect-only -q
.\.venv\Scripts\python.exe -m pytest tests --collect-only -q -m "not camera and not core_demo and not under_stabilization"
.\.venv\Scripts\python.exe -m pytest tests --collect-only -q -m under_stabilization
```

The manifest requires serial execution. Both `--workers 0` and `--workers 1` run in one pytest process. The default HTML report is `reports/supervisor_demo_report.html`. The `reports/` directory is gitignored. Use `--html` to choose an output path. The runner returns pytest's exit code. Camera-only mode selects the explicit physical-camera workflow in the manifest and defaults to headed Chromium. Review the existing happy-path configuration and prepare the camera and controlled identity data before running it.

## Classification

- `core_demo` is assigned at collection to exact entries in the supervisor manifest. A camera-dependent entry in that manifest is a collection error.
- `camera` covers direct capture and fixtures or helpers that can fall back to physical capture. Use `-m "not camera"` for a broader no-camera collection. Keep existing genuine camera tests available through `-m camera`.
- `under_stabilization` applies to exact manifest entries with reasons in `UNDER_STABILIZATION.md`. The coverage matrix records which business requirements each issue affects. Extended regression includes the remaining existing tests.
- Respect the existing write categories `document_write`, `screening_write`, `risk_write`, and `happy_path`. A marker classifies a test and provides no permission to modify a record.

## Test changes and data

- Reuse page objects and fixture patterns. Prefer accessible locators and scoped Ant Design overlays. Synchronize on the exact response or visible application state and assert resulting data, status, route and client identity where applicable.
- Use unique synthetic QA records or explicitly approved disposable IDs for writes. Keep read-only reference IDs separate. Use pre-verified QA records for downstream Documents, Screening, KYC and Risks coverage when the test needs only existing verified state. Check the expected ID and record type before write actions. Use a dedicated buyer, seller or editable QA user when the test associates or modifies those records.
- Configure `TEST_EMAIL` and `TEST_PASSWORD` in the local `.env`. `TEST_INDIVIDUAL_CLIENT_ID` and `TEST_ENTITY_CLIENT_ID` are read references. `TEST_INDIVIDUAL_DOCUMENT_CLIENT_ID` can override the Documents-specific fallback. Use `TEST_INDIVIDUAL_WRITE_CLIENT_ID` and `TEST_ENTITY_WRITE_CLIENT_ID` only for dedicated disposable records, with the corresponding fixture gates. The existing KYC write fixture shares the Documents fallback, so use distinct provisioned records before scheduling those writes alongside Documents checks.
- Preserve existing assertions and do not add sleeps or retries to mask failures. Keep browser artifacts, credentials and client data out of shared reports. Never substitute a fake camera result for actual verification.
