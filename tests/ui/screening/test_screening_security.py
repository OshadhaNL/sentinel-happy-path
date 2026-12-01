import os
import re

import pytest

from urllib.parse import urlsplit

from playwright.sync_api import expect

from pages.loginPage import LoginPage
from pages.screening.screeningPage import ScreeningPage


def screening_url(base_url):

    parts = urlsplit(base_url)

    return (
        f"{parts.scheme}://{parts.netloc}"
        f"{ScreeningPage.PATH}"
    )


def assert_access_denied(page):

    expect(page).to_have_url(
        re.compile(
            r".*/nolimit/login(?:[/?#].*)?$"
        ),
        timeout=30000,
    )

    expect(
        page.get_by_role(
            "heading",
            name="Log in",
            exact=True,
        )
    ).to_be_visible(timeout=30000)

    expect(
        page.get_by_role(
            "heading",
            name="Screening",
            exact=True,
        )
    ).not_to_be_visible()


@pytest.mark.ui
class TestScreeningSecurity:

    def test_negative_direct_screening_access_without_login(
        self,
        page,
        base_url,
    ):

        page.goto(
            screening_url(base_url),
            wait_until="domcontentloaded",
        )

        assert_access_denied(page)

    def test_negative_screening_access_after_logout(
        self,
        page,
        base_url,
    ):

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
            re.compile(r".*/nolimit/app/home/?$"),
            timeout=60000,
        )

        screening = ScreeningPage(page)

        screening.open(base_url)

        page.locator(
            'button[title="Logout"]'
        ).click()

        dialog = page.get_by_role(
            "dialog",
            name="Confirm Logout",
        )

        expect(dialog).to_be_visible()

        dialog.get_by_role(
            "button",
            name="Yes, Logout",
            exact=True,
        ).click()

        assert_access_denied(page)

        page.goto(
            screening_url(base_url),
            wait_until="domcontentloaded",
        )

        assert_access_denied(page)

    def test_negative_browser_back_after_screening_logout(
        self,
        page,
        base_url,
    ):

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
            re.compile(r".*/nolimit/app/home/?$"),
            timeout=60000,
        )

        ScreeningPage(page).open(base_url)

        page.locator(
            'button[title="Logout"]'
        ).click()

        page.get_by_role(
            "dialog",
            name="Confirm Logout",
        ).get_by_role(
            "button",
            name="Yes, Logout",
            exact=True,
        ).click()

        assert_access_denied(page)

        page.go_back(
            wait_until="domcontentloaded"
        )

        assert_access_denied(page)