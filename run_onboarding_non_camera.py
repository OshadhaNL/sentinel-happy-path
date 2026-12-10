"""Run existing onboarding tests without starting real camera verification."""
import argparse
import os
from pathlib import Path
import pytest
from pages.clientReusePolicy import REUSE_VERIFIED_TESTS, VERIFIED_WORKFLOW_CAMERA_TESTS

ROOT = Path(__file__).resolve().parent
INDIVIDUAL = "tests/ui/test_individual_onboarding_page.py"
LEGACY = "tests/ui/test_main_onboarding_page.py"
LEGACY_CONSENT = {
    "test_consent_content_controls_and_cancel", "test_consent_close_x",
    "test_individual_consent_agree_navigates", "test_existing_individual_popup_and_okay",
    "test_existing_individual_close_x", "test_consent_checkbox_agree_and_close_controls",
    "test_consent_full_text_and_cancel", "test_existing_client_popup_fields_and_okay",
    "test_existing_client_close_returns_to_consent", "test_consent_close_is_in_top_right",
    "test_consent_agree_is_blocked_until_checkbox_selected", "test_existing_client_values_and_return_to_consent",
}
# Keep the original reuse policy, but exclude tests that inspect or alter state
# not guaranteed by a generic verified seed. No automatic creation fallback.
SEED_EXCLUDED = {"test_risk_partial_441_inspect_update_notification"}
CAMERA_FIXTURES = {"docs_gap_ready", "kyc_verification_complete", "kyc_ready", "risk_ready"}

class NonCameraSelection:
    def __init__(self, seed):
        self.seed = seed

    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, config, items):
        keep, deferred = [], []
        reasons = {}
        for item in items:
            path = item.path.relative_to(ROOT).as_posix()
            name = item.originalname
            reason = None
            if path == LEGACY and name in LEGACY_CONSENT:
                reason = "obsolete internal consent expectation (preserved)"
            elif path == INDIVIDUAL:
                if name in REUSE_VERIFIED_TESTS:
                    if not self.seed or name in SEED_EXCLUDED:
                        reason = "verified seed required or seed scenario not approved"
                elif (name in VERIFIED_WORKFLOW_CAMERA_TESTS or
                      CAMERA_FIXTURES.intersection(item.fixturenames) or
                      item.get_closest_marker("camera")):
                    reason = "real verification dependency"
            elif item.get_closest_marker("camera"):
                reason = "camera marker"
            if reason:
                deferred.append(item)
                reasons[reason] = reasons.get(reason, 0) + 1
            else:
                keep.append(item)
        items[:] = keep
        if deferred:
            config.hook.pytest_deselected(items=deferred)
        print("\nOnboarding selection:", len(keep), "selected;", len(deferred), "deferred")
        for reason, count in sorted(reasons.items()):
            print(f"  {count}: {reason}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--section", choices=["all", "main", "pending", "individual", "entity"], default="all")
    parser.add_argument("--verified-client", default="", help="Explicitly approved verified pending QA individual ID")
    parser.add_argument("--collect-only", action="store_true")
    parser.add_argument("--headed", action="store_true")
    parser.add_argument("--failed-first-run", action="store_true", help="Select the 20 failures from the first non-camera run")
    args = parser.parse_args()
    os.chdir(ROOT)
    seed = args.verified_client.strip()
    if seed:
        import re
        if not re.fullmatch(r"SENTINEL[A-Za-z0-9]+", seed):
            parser.error("Invalid verified client reference")
    os.environ["SENTINEL_NO_REAL_CAMERA"] = "1"
    os.environ["HAPPY_PATH_ALLOW_CAMERA"] = "0"
    os.environ["TEST_REUSE_VERIFIED"] = "1" if seed else "0"
    os.environ["TEST_REUSE_USE_EXISTING"] = "1" if seed else "0"
    os.environ["TEST_REUSE_CLIENT_ID"] = seed
    from dotenv import load_dotenv
    load_dotenv()
    from config.settings import BASE_URL
    from urllib.parse import urlsplit
    if urlsplit(BASE_URL).netloc != "sentinel-austrac-qa.northlark.com" or urlsplit(BASE_URL).scheme != "https":
        parser.error("This runner is restricted to the Sentinel QA environment")
    sections = {
        "main": [LEGACY, "tests/ui/onboarding/test_main_onboarding_page.py"],
        "pending": ["tests/ui/onboarding/test_pending_onboarding_page.py"],
        "individual": [INDIVIDUAL, "tests/ui/test_individual_onboarding_functional_gaps.py"],
        "entity": sorted(str(p.relative_to(ROOT)) for p in (ROOT / "tests/ui").glob("test_entity*.py")),
    }
    paths = [p for group in sections.values() for p in group] if args.section == "all" else sections[args.section]
    if args.failed_first_run:
        paths = ['tests/ui/test_main_onboarding_page.py::TestMainOnboarding::test_analyst_label_filter_and_options[chromium]', 'tests/ui/test_main_onboarding_page.py::TestMainOnboarding::test_selected_card_role_label_and_disabled_proceed[chromium-entity]', 'tests/ui/test_main_onboarding_page.py::TestMainOnboarding::test_analyst_dropdown_displays_available_names[chromium]', 'tests/ui/test_main_onboarding_page.py::TestMainOnboarding::test_analyst_filter_matches_visible_created_by_values[chromium-Senith Admin]', 'tests/ui/test_main_onboarding_page.py::TestMainOnboarding::test_role_dropdown_position_and_proceed_position[chromium-entity]', 'tests/ui/onboarding/test_pending_onboarding_page.py::TestPendingOnboarding::test_positive_analyst_dropdown_options[chromium]', 'tests/ui/onboarding/test_pending_onboarding_page.py::TestPendingOnboarding::test_positive_analyst_filter_is_single_select[chromium]', 'tests/ui/onboarding/test_pending_onboarding_page.py::TestPendingOnboarding::test_positive_search_resets_pagination[chromium]', 'tests/ui/test_individual_onboarding_functional_gaps.py::test_positive_individual_gap_resume_exact_pending_client[chromium]', 'tests/ui/test_entity_onboarding_functional_gaps.py::test_positive_entity_gap_resume_exact_pending_client[chromium]', 'tests/ui/test_entity_onboarding_functional_gaps.py::test_negative_entity_gap_pending_navigation_isolation[chromium]', 'tests/ui/test_entity_onboarding_functional_gaps.py::test_negative_entity_gap_process_access_after_logout[chromium-Screening]', 'tests/ui/test_entity_onboarding_functional_gaps.py::test_negative_entity_gap_process_access_after_logout[chromium-Risk Assessment]', 'tests/ui/test_entity_onboarding_functional_gaps.py::test_negative_entity_gap_process_access_after_logout[chromium-Ownership]', 'tests/ui/test_entity_profile_documents_risk_gaps.py::test_positive_entity_risk_saved_state_after_reload[chromium]', 'tests/ui/test_entity_profile_documents_risk_gaps.py::test_negative_entity_risk_state_after_client_switch[chromium]', 'tests/ui/test_entity_remaining_gaps.py::test_positive_entity_ownership_reload[chromium]', 'tests/ui/test_entity_remaining_gaps.py::test_negative_entity_ownership_client_switch[chromium]', 'tests/ui/test_entity_remaining_gaps.py::test_negative_entity_screening_client_switch[chromium]', 'tests/ui/test_entity_onboarding_functional_gaps.py::test_negative_entity_gap_process_access_after_logout[chromium-KYC Form]']
    options = paths + ["-n", "0", "-v", "-s", "--tb=short", "-rs", "--tracing=retain-on-failure"]
    if args.collect_only:
        options += ["--collect-only", "-q"]
    else:
        (ROOT / "reports").mkdir(exist_ok=True)
        options += [f"--html=reports/onboarding_{args.section}_non_camera{'_failed_rerun' if args.failed_first_run else ''}.html", "--self-contained-html"]
    if args.headed:
        options.append("--headed")
    return pytest.main(options, plugins=[NonCameraSelection(seed)])

if __name__ == "__main__":
    raise SystemExit(main())
