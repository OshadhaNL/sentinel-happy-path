# Individual KYC final coverage

59 previous tests retained; 13 new parametrized executions (72 total). Run serially.

Temporary TODOs: blank legal name, malformed email, alphabetic contact, future DOB, duplicate nationality, empty passport, no wealth. Manual acceptance is not requirement approval. Future DOB and duplicate nationality are selection-only. Blank passport and no wealth tests skip if no distinct baseline; nationality save skips if original country is absent. Date picker ISO title and navigation selectors need live confirmation.

Writes restricted to explicitly authorized QA profile. Restoration in finally is best effort; interrupted runs or app failures may leave changes. Snapshot covers four text fields, two addresses and wealth, not every KYC field. Nationality save keeps existing structure; full Single/Dual/Multiple save persistence and passport/date restoration are not implemented. Cross-client test uses a second login, which may conflict with session policy. Logout test verifies UI access only, not API authorization or role-based writes. No live execution performed.

Run: python -m pytest tests/ui/profiles/individual/test_individual_kyc_page.py -k final -n 0 -v -s --headed --tb=short -rs --tracing=retain-on-failure


Readiness fix: writable profile waits for successful client-specific GET /kyc-form and stable UI snapshot, allowing blank name. Already-target values skip rather than claiming a tested transition. Run serially. Network endpoint and UI timing require live verification.
