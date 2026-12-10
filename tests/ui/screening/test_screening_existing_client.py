import os
import re

import pytest

from playwright.sync_api import expect

from pages.login.loginPage import LoginPage

from pages.screening.screeningExistingClientPage import (
    ScreeningExistingClientPage,
)


CLIENT_TYPES = (
    "individual",
    "organization",
)


@pytest.fixture
def screening(page, base_url):

    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")

    assert email, "TEST_EMAIL is required"
    assert password, "TEST_PASSWORD is required"

    login = LoginPage(page)

    login.open(base_url)
    login.enter_email(email)
    login.enter_password(password)
    login.click_login()

    expect(page).to_have_url(
        re.compile(r".*/nolimit/app/home/?$"),
        timeout=60000,
    )

    obj = ScreeningExistingClientPage(page)
    obj.open(base_url)

    return obj


# Read-only QA fixtures. Optional environment overrides remain supported.
DEFAULT_SCREENING_CLIENTS = {
    "individual": "Automation8512378d92584857 Tester",
    "organization": "Test Narasimman",  # Existing screened QA entity.
}


def get_client_name(screening, client_type, *, screened=False):
    if screened:
        key = f"TEST_SCREENING_{client_type.upper()}_CLIENT_NAME"
        name = os.getenv(key) or DEFAULT_SCREENING_CLIENTS[client_type]
        if name:
            screening.search_clients(name)
            return name
        names = screening.available_names(client_type)
        for candidate in names:
            screening.select_existing_client(client_type, candidate)
            # Wait for either a screened party or the explicit empty state.
            cards = screening.screened_matches_cards
            empty = screening.page.get_by_text(re.compile(r"^No data was found to render\.?$"))
            ready = screening.connected_cards.first.or_(empty).filter(visible=True).first
            expect(ready).to_be_visible(timeout=30000)
            if cards.count():
                return candidate
        pytest.fail(f"No {client_type} with existing screening matches found in the loaded Group list. Configure DEFAULT_SCREENING_CLIENTS once with a suitable QA client.")

    names = screening.available_names(client_type)
    if not names:
        pytest.skip(f"No existing {client_type} clients available")
    return names[0]


@pytest.mark.ui
class TestExistingClientScreening:

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_cards_visible(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type)

        assert name.strip()

        expect(
            screening.cards_by_type(client_type).first
        ).to_be_visible()

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_opens_results(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type, screened=True)

        results = screening.open_existing_client(
            client_type,
            name,
        )

        results.assert_loaded(results.connected_party_name)

        expect(results.results_table).to_be_visible()

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_result_headers(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type, screened=True)

        results = screening.open_existing_client(
            client_type,
            name,
        )

        results.assert_headers()

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_category_counts(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type, screened=True)

        results = screening.open_existing_client(
            client_type,
            name,
        )

        counts = results.wait_for_counts()

        assert sum(counts.values()) == results.count()

        assert all(
            count >= 0 for count in counts.values()
        )

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_category_navigation(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type, screened=True)

        results = screening.open_existing_client(
            client_type,
            name,
        )

        for category in results.CATEGORIES:

            results.choose_category(category)

            results.assert_category_rows(category)

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_match_details(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type, screened=True)

        results = screening.open_existing_client(
            client_type,
            name,
        )

        counts = results.wait_for_counts()

        for category, count in counts.items():

            if count > 0:

                results.choose_category(category)

                profile_name, profile_id = results.open_match(
                    results.rows.first
                )

                assert profile_name
                assert profile_id

                results.back_to_matches(results.connected_party_name)

                return

        pytest.fail(f"Configured screened client has no matches: {name}")

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_back_navigation(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type, screened=True)

        screening.open_existing_client(
            client_type,
            name,
        )

        screening.return_to_group()

        expect(screening.client_cards.first).to_be_visible()

    @pytest.mark.parametrize(
        "first_type,second_type",
        [
            ("individual", "individual"),
            ("individual", "organization"),
            ("organization", "individual"),
            ("organization", "organization"),
        ],
    )
    def test_positive_switch_between_existing_clients(
        self,
        screening,
        first_type,
        second_type,
    ):

        first_names = screening.available_names(first_type)
        second_names = screening.available_names(second_type)

        pairs = [
            (first, second)
            for first in first_names
            for second in second_names
            if first != second
        ]

        if not pairs:
            pytest.skip(
                "Two distinguishable clients are required"
            )

        first_name, second_name = pairs[0]

        first_ref = screening.select_existing_client(first_type, first_name)
        second_ref = screening.select_existing_client(second_type, second_name)
        assert first_ref != second_ref
        screening.assert_client(second_name)

    def test_negative_nonexistent_group_client(
        self,
        screening,
    ):

        import uuid

        name = "QA_NONEXISTENT_" + uuid.uuid4().hex

        screening.search_clients(name)

        expect(screening.client_cards).to_have_count(
            0,
            timeout=30000,
        )