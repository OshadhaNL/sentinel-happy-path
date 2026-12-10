# Critical release update

Extract over a backed-up project, preserving local .env, tenant JSON and approved test_data files. No credentials or identity documents are bundled. Use only an approved isolated QA tenant for writes. Existing flags and specialized fixtures are still required; no automatic approval is granted.

Changes: runtime policy evaluation, visible sidebar feature discovery on successful login (explicit false wins), run-local registry of observed and created pending IDs, verified pending record seeding after the existing entity creation assertion, activity log ID discovery, empty pending table handling, exact skipped-node retry, explicit strict GO/NO-GO in JSON/PDF/console. Retry reports are partial and never inherit prior passes. Run full suite for release evidence. Feature visibility does not establish full entitlement. Existing catalogue gaps remain blockers. Pending seeds remain in QA; no automatic cleanup. Verified profiles, transactions, screening resolution, email and payment preparation remain manual. No live browser verification performed.

Retry: python run_release_critical.py --tenant YOUR_TENANT --no-camera --approved-qa --allow-writes --retry-skipped PATH_TO_PREVIOUS_CRITICAL_RELEASE_JSON

For camera retry use --camera-only --headed instead of --no-camera. For full run use --headed without camera filter. Existing safety flags apply.
