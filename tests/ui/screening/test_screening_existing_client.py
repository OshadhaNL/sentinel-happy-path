import os
import re

import pytest

from playwright.sync_api import expect

from pages.loginPage import LoginPage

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


def get_client_name(screening, client_type):

    names = screening.available_names(client_type)

    if not names:
        pytest.skip(
            f"No existing {client_type} clients available"
        )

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

        name = get_client_name(screening, client_type)

        results = screening.open_existing_client(
            client_type,
            name,
        )

        results.assert_loaded(name)

        expect(results.results_table).to_be_visible()

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_result_headers(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type)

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

        name = get_client_name(screening, client_type)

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

        name = get_client_name(screening, client_type)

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

        name = get_client_name(screening, client_type)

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

                results.back_to_matches(name)

                return

        pytest.skip(
            f"No matches available for {name}"
        )

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_existing_client_back_navigation(
        self,
        screening,
        client_type,
    ):

        name = get_client_name(screening, client_type)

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

        screening.open_existing_client(
            first_type,
            first_name,
        )

        screening.return_to_group()

        results = screening.open_existing_client(
            second_type,
            second_name,
        )

        results.assert_loaded(second_name)

        expect(results.summary).to_have_text(
            re.compile(
                rf"^\s*Showing\s+[\d,]+\s+matches"
                rf"\s+for\s+{re.escape(second_name)}\s*$",
                re.I,
            )
        )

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