# Sentinel happy path suite

## Installation and safety
Extract into a new folder first. Keep your original Git checkout, .env and local reports. Copy your own .env locally; never commit it. Review the existing test_data documents for authorization and synthetic identity content before running camera or public Mailinator workflows. Existing test fixtures are preserved, not independently certified synthetic. Run only against the QA host. Do not run alongside other users or suites that change shared configuration. These tests create persistent QA clients, transactions, forms and users; no automatic deletion is attempted because a safe deletion workflow is not established. Config restores its snapshot. Existing regression tests retain their original guards.

PowerShell:
```powershell
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest tests/happy_path --collect-only -q
$env:HAPPY_PATH_ALLOW_WRITES="1"
$env:HAPPY_PATH_ALLOW_TEST_PAYMENT="1"
$env:TRANSACTIONS_ALLOW_WRITES="1"
$env:TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED="1"
$env:SCREENING_ALLOW_ANALYZE="1"
$env:SCREENING_TEST_NAME="<approved synthetic identity>"
python -m pytest tests/happy_path -n 0 -v -s --tb=short --tracing=retain-on-failure --html=happy_path_report.html --self-contained-html
```
Only set each permission after confirming the relevant QA data and external services are approved. Stripe helpers enforce test mode. For real camera cases, additionally set HAPPY_PATH_ALLOW_CAMERA=1 and use --headed. For user creation, set HAPPY_PATH_ALLOW_USER_CREATION=1 and HAPPY_PATH_USER_EMAIL_DOMAIN to an approved controlled test mailbox domain. Do not use a public inbox for staff accounts. Missing permissions skip the corresponding workflows. To run without camera use `-m "not camera"`. To run existing regression only use `python -m pytest tests/ui tests/functions -n 0` (existing tests may have their own write gates).

## Coverage and boundaries
- HP-001: fresh individual, camera verification, existing screening results, KYC save/reload, risk calculation and completion, exact profile reference, logout. Uses the current consent-free internal workflow. Does not initiate a new screening request or implement approval signatures; requires the ordinary completion action to be available. Low-risk values are synthetic test inputs, not a compliance decision for a real client.
- HP-002: internal entity creation, document staging, exact pending record, KYC navigation and risk calculation. Partial journey: no internal payment, KYC save, ownership creation or final approval; existing internal scripts do not establish a verified completion workflow.
- HP-003/004: reuse existing successful invitation payment/submission helpers and exact pending-record verification. Individual needs real camera. Entity does not.
- HP-005: create unique transaction, edit value, upload synthetic PNG, reload and verify ID/value/document persistence. Uses existing first-distinct-party selection, so confirm all available parties are disposable QA data.
- HP-006: approved synthetic name, non-ongoing screening and results tabs.
- HP-007: create Analyst user and verify email/role in paginated table. Partial journey: activation and new-user login not implemented because the supplied tests do not establish activation/password setup.
- HP-008: reuse passing V6 config reminder/expiry workflow and restoration fixture; intentionally includes expiry rejection as the expected business outcome.
- HP-009: Form 6 and Form 6A draft creation and reopen; no external signature request.

## Cleanup and verification
Baseline: 3348 collected nodes. After cleanup and additions: 3358 nodes, all original node IDs retained, 10 added. Six shadowed test definitions removed from individual onboarding tests (later effective definitions unchanged). Removed unused byte-identical pages/profilesPage.py; canonical pages/profiles/profilesPage.py retained. Legacy header, onboarding and invitation tests retained because they are not exact duplicates. Backup profiles tests excluded from distribution, not deleted from original archive; some may contain unique historical coverage. Diagnostic text files, generated reports, screenshots, IDE metadata, caches, .venv, .git and .env excluded. Empty package initializers added for predictable imports. Added dependencies used by existing tests and new markers. Original ZIP untouched. No live QA execution performed; collection and syntax validation do not establish that the new workflows pass. Local environment lacks pytest-xdist; skip guard tested without -n. Existing known bugs are not suppressed.
