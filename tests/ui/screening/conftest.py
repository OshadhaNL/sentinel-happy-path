"""Screening-only execution safeguards."""

import os
import pytest


@pytest.fixture(autouse=True)
def screening_permissions(request):

    name = request.node.originalname or request.node.name
    module = request.node.module.__name__.split(".")[-1]

    writes = (
        "ongoing_screening_added" in name
        or "ongoing_enrollment" in name
        or "ongoing_analyze" in name
        or "organization_ongoing" in name
        or "remove_" in name
        or "upload_without_file" in name
        or (
            "update_" in name
            and module == "test_screening_functional_page"
        )
        or "ongoing_record" in request.fixturenames
        or module == "test_screening_resolution_persistence"
    )

    analyze = (
        writes
        or module in {
            "test_screening_functional_page",
            "test_screening_named_categories",
            "test_screening_results_page",
            "test_screening_match_details_page",
        }
        or "analyze" in name
        or "non_ongoing_screening" in name
        or "screening_result_" in name
        or "screening_results" in name
    )

    if analyze and os.getenv("SCREENING_ALLOW_ANALYZE") != "1":
        pytest.skip(
            "Set SCREENING_ALLOW_ANALYZE=1"
        )

    if (writes and module == "test_screening_daily_page"
            and "ongoing_record" in request.fixturenames
            and os.getenv("SENTINEL_ACTIVE_CRITICAL_TENANT") == "ann-reardon-real-estate"):
        from config.release_execution import ann_reviewed
        if ann_reviewed(request.node):
            return

    if writes and any(
        os.getenv(key) != "1"
        for key in (
            "SCREENING_ALLOW_WRITES",
            "SCREENING_DISPOSABLE_DATA_CONFIRMED",
        )
    ):
        pytest.skip(
            "Approved disposable QA writes require both write opt-ins"
        )