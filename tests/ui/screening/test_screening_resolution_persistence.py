from config.tenant_loader import tenant_text, tenant_data
import os
import re

import pytest

from playwright.sync_api import expect

from pages.login.loginPage import LoginPage

from pages.screening.screeningDailyPage import (
    ScreeningDailyPage,
)

from pages.screening.screeningFunctionalPage import (
    ScreeningFunctionalPage,
)

from pages.screening.screeningMatchDetailsPage import (
    ScreeningMatchDetailsPage,
)


RESOLUTIONS = (
    "Positive Hits",
    "False Hits",
    "Possible Hits",
)


@pytest.fixture
def disposable_screening(page, base_url):

    name = os.getenv("SCREENING_PERSISTENCE_NAME")
    profile_id = os.getenv("SCREENING_PERSISTENCE_PROFILE_ID")

    if not name or not profile_id:
        pytest.skip(
            "Configure an approved disposable Daily Screening record"
        )

    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")

    assert email
    assert password

    login = LoginPage(page)

    login.open(base_url)
    login.enter_email(email)
    login.enter_password(password)
    login.click_login()

    expect(page).to_have_url(
        re.compile(tenant_text(r".*/nolimit/app/home/?$")),
        timeout=60000,
    )

    daily = ScreeningDailyPage(page)

    daily.open(base_url)
    daily.open_daily()

    row = daily.daily_row_by_id(profile_id)

    expect(row).to_have_count(1)

    expect(
        row.locator("button.table-link")
    ).to_have_text(name)

    record = {
        "name": name,
        "profile_id": profile_id,
    }

    daily.open_daily_record(record)

    results = ScreeningFunctionalPage(page)

    results.assert_loaded(name)
    results.wait_for_counts()

    return results, name


def open_resolved_match(results, destination):

    counts = results.wait_for_counts()

    for source in RESOLUTIONS:

        if source == destination:
            continue

        if counts[source] > 0:

            results.choose_category(source)

            name, profile_id = results.open_match(
                results.rows.first
            )

            details = ScreeningMatchDetailsPage(
                results.page
            )

            details.assert_loaded()

            expect(
                details.resolution.locator(
                    ".ant-select-selection-item"
                )
            ).to_have_text(source)

            return details, source, profile_id, counts

    pytest.skip(
        "No suitable resolved match available"
    )


def assert_resolution(details, resolution):

    expect(
        details.resolution.locator(
            ".ant-select-selection-item"
        )
    ).to_have_text(
        resolution,
        timeout=30000,
    )


def save_resolution(details, resolution):

    details.choose_resolution(resolution)

    details.update.click()

    expect(details.update).to_be_enabled(
        timeout=60000
    )

    assert_resolution(details, resolution)


def reopen_match(results, name, category, profile_id):

    results.back_to_matches(name)

    results.choose_category(category)

    row = results.row_by_id(profile_id)

    expect(row).to_be_visible(timeout=30000)

    results.open_match(row)

    details = ScreeningMatchDetailsPage(
        results.page
    )

    details.assert_loaded()

    assert details.profile_id() == profile_id

    return details


@pytest.mark.ui
class TestScreeningResolutionPersistence:

    @pytest.mark.parametrize("destination", RESOLUTIONS)
    def test_positive_resolution_persists_after_refresh(
        self,
        disposable_screening,
        destination,
    ):

        results, name = disposable_screening

        details, source, profile_id, before = (
            open_resolved_match(
                results,
                destination,
            )
        )

        try:

            save_resolution(details, destination)

            details.page.reload(
                wait_until="domcontentloaded"
            )

            details.assert_loaded()

            assert details.profile_id() == profile_id

            assert_resolution(details, destination)

        finally:

            details.assert_loaded()

            save_resolution(details, source)

    @pytest.mark.parametrize("destination", RESOLUTIONS)
    def test_positive_resolution_category_count_persistence(
        self,
        disposable_screening,
        destination,
    ):

        results, name = disposable_screening

        details, source, profile_id, before = (
            open_resolved_match(
                results,
                destination,
            )
        )

        try:

            save_resolution(details, destination)

            results.back_to_matches(name)

            expected = before.copy()

            expected[source] -= 1
            expected[destination] += 1

            expect(
                results.category(source)
            ).to_contain_text(
                f"({expected[source]:,})",
                timeout=30000,
            )

            expect(
                results.category(destination)
            ).to_contain_text(
                f"({expected[destination]:,})",
                timeout=30000,
            )

            after = results.wait_for_counts()

            assert after == expected

            assert sum(after.values()) == sum(
                before.values()
            )

            results.choose_category(destination)

            row = results.row_by_id(profile_id)

            expect(row).to_be_visible()

            results.open_match(row)

            details.assert_loaded()

            assert_resolution(details, destination)

        finally:

            if not details.report.is_visible():

                results.choose_category(destination)

                results.open_match(
                    results.row_by_id(profile_id)
                )

            assert details.profile_id() == profile_id

            save_resolution(details, source)

    @pytest.mark.parametrize("destination", RESOLUTIONS)
    def test_negative_unsaved_resolution_not_persisted(
        self,
        disposable_screening,
        destination,
    ):

        results, name = disposable_screening

        details, source, profile_id, before = (
            open_resolved_match(
                results,
                destination,
            )
        )

        details.choose_resolution(destination)

        assert_resolution(details, destination)

        # Deliberately do not click Update.

        details.page.reload(
            wait_until="domcontentloaded"
        )

        details.assert_loaded()

        assert details.profile_id() == profile_id

        assert_resolution(details, source)

        results.back_to_matches(name)

        assert results.wait_for_counts() == before