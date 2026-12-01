# Run tests without PowerShell environment setup
Keep your existing local `.env` for login credentials. `config/execution_defaults.py` is loaded automatically by root conftest after dotenv. Existing environment/.env overrides take precedence. Defaults are applied only for the Sentinel QA host. No production execution is authorized by this change.

Run all happy paths serially:

    python -m pytest tests/happy_path -n 0 -v -s --headed --tb=short --html=happy_path_report.html --self-contained-html

Without camera:

    python -m pytest tests/happy_path -m "not camera" -n 0 -v -s --tb=short

Full regression (serial):

    python -m pytest tests -n 0 -v --tb=short -rs

The defaults enable QA writes, screening calls, test payment and real camera happy paths. Review those switches and existing identity documents before execution. These can create persistent records and use external services. Do not use real client data in public inboxes. Disable any unapproved capability in the settings file.

One-time setup still required for tests that need existing disposable records: ENTITY_WRITE_ID, INDIVIDUAL_WRITE_ID, CONNECTED_PARTY_ID, USER_EMAIL_DOMAIN, and scenario-specific OPTIONAL entries. Do not use read-only IDs for writes. Existing read IDs are historical and not live-verified. Login rate-limit and named document deletion remain off until explicitly configured. Some legacy tests require seeded data or exact expected API responses. They may skip or fail until configured; no assertions were removed. See original test fixtures for requirements. The older HAPPY_PATH_GUIDE.md permission commands are superseded by this file.
