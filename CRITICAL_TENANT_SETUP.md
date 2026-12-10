# Critical release testing in the original Sentinel project

Install this patch into the original project corresponding to sentinel-automation(7).zip. Back up/commit current work first. No test files are deleted; original NoLimit usage without --tenant remains supported. Shared page objects are adapted, but only the critical selection is verified for collection. Do not use the rest of the detailed suite for other tenants on the basis of this patch.

1. Copy `config/tenants/tenant_template.json` to `config/tenants/<tenant>.json`.
2. Enter actual slug, approved HTTPS frontend/API origins (no trailing slash), credential_prefix. For example `NEWTENANT`. Set `approved_qa` true only for an approved QA/staging tenant. Mark features true/false as appropriate. Null = unconfirmed, and relevant tests are skipped. Do not put secrets in JSON. In local `.env` set `NEWTENANT_TEST_EMAIL` and `NEWTENANT_TEST_PASSWORD`; use a dedicated QA account. The tenant runner ignores legacy TEST_EMAIL, TEST_PASSWORD and other generic old data.
3. Collect: `python run_release_critical.py --tenant <tenant> --no-camera --collect-only`.
4. Audit: `python run_release_critical.py --tenant <tenant> --audit-data`. Blank required records cause relevant scenarios to be skipped (NOT VERIFIED); some blank fields only affect optional tests. The audit is not a complete data or business-rule validation.
5. Start conservative non-write selection: `python run_release_critical.py --tenant <tenant> --no-camera --approved-qa`. Existing UI actions may have implicit side effects (e.g. session/notification state). This is not a network write firewall. Use only synthetic QA records.
6. Prepare real seed data in this tenant: two distinct pending individual and entity references, processed individual verification, completed individual KYC/documents/risk records, disposable individual KYC/write and entity write records, eligible unique buyer/seller names, screening record, audit record and test documents. Separate read-only and writable IDs. Use approved synthetic test files under existing test_data paths. Review feature visibility, available roles, risk thresholds (original suite uses 5 and 15), config switches, expected messages, and invitation timing. Existing code includes dynamic first-record selection and mutation; confirm entire test tenant contains only disposable data before allowing writes. No production testing.
7. If all writes approved, set isolated_disposable_qa and reviewed_critical_data_and_rules true. Add relevant approved flags to enable_flags (examples below). Never blindly turn everything on. Explicitly approve synthetic email and Stripe sandbox where applicable. Existing Mailinator tests use public mailboxes; do not run them for real client data or private credentials. Camera requires separate approved synthetic identity documents. Some legacy tests can skip or require manual verification.
8. Execute: `python run_release_critical.py --tenant <tenant> --no-camera --approved-qa --allow-writes`. Camera separately: `python run_release_critical.py --tenant <tenant> --camera-only --headed --approved-qa --allow-writes`. To run all selected tests with camera use --headed without either camera filter. Use serial execution only. Reports are under reports/release_critical/<tenant>/<timestamp> (HTML, PDF, JSON); keep reports private.

## Existing environment switches

Choose only the applicable and approved keys in JSON `enable_flags` (each selected flag becomes 1; the rest 0):

- General workflows: HAPPY_PATH_ALLOW_WRITES
- Transactions: TRANSACTIONS_ALLOW_WRITES, TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED
- Screening: SCREENING_ALLOW_ANALYZE, SCREENING_ALLOW_WRITES, SCREENING_DISPOSABLE_DATA_CONFIRMED
- Documents / risk: TEST_ENTITY_ALLOW_WRITES, TEST_ENTITY_ALLOW_RISK_CHANGES, TEST_ENTITY_ALLOW_SUBMIT, TEST_ENTITY_ALLOW_DELETE_CANCEL, TEST_INDIVIDUAL_ALLOW_DOCUMENT_CHANGES, RISK_TEST_ALLOW_CHANGES
- Configuration: CONFIG_ALLOW_PERSISTENT_WRITES, CONFIG_ALLOW_TEMPORARY_UI
- Invitations: HEADER_ALLOW_INVITATION_WRITES, HEADER_ALLOW_MAILINATOR_E2E, CONFIG_ALLOW_INVITATION_E2E (approved_synthetic_email required)
- User creation: HAPPY_PATH_ALLOW_USER_CREATION (approved_synthetic_email required, controlled test domain)
- Payments: HAPPY_PATH_ALLOW_TEST_PAYMENT, HEADER_ALLOW_TEST_PAYMENT (approved_sandbox_payment required; verify test-mode checkout)

The original test suite remains authoritative for its internal opt-in gates. Some selected tests do not use explicit gates and are therefore only permitted with --allow-writes and isolated QA approval. A missing feature/seed or disabled workflow is not a pass. The source has not been run against a second actual tenant. The original 126-requirement catalogue includes manual/partial requirements, which still need verification before release. The conservative initial run is not a complete release gate.

Offline checks: 286 collected, 274 without camera, 12 camera-only with fictional tenant, no network calls. Environment lacks pytest-playwright, pytest-xdist and pytest-html so collection used pytest with the existing plugin, without these CLI options; normal local runner needs existing plugins. No new package dependency required. Camera classification depends on existing markers.
