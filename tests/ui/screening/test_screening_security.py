from config.tenant_loader import tenant_text, tenant_data
import os
import re

import pytest

from urllib.parse import urlsplit

from playwright.sync_api import expect

from pages.login.loginPage import LoginPage
from pages.homePage import HomePage
from pages.sidebarPage import SidebarPage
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
            tenant_text(r".*/nolimit/login(?:[/?#].*)?$")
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

    expect(page.locator("nav.navbar")).to_be_hidden()
    expect(page.locator(".home-page")).to_be_hidden()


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
            re.compile(tenant_text(r".*/nolimit/app/home/?$")),
            timeout=60000,
        )

        screening = ScreeningPage(page)

        screening.open(base_url)

        HomePage(page).logout()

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
            re.compile(tenant_text(r".*/nolimit/app/home/?$")),
            timeout=60000,
        )

        # Match the manual journey: use the sidebar, not a document-level goto.
        SidebarPage(page).navigate_to("Screening")
        expect(page).to_have_url(re.compile(tenant_text(r".*/nolimit/app/screening/?$")), timeout=30000)
        ScreeningPage(page).assert_loaded()

        HomePage(page).logout()

        assert_access_denied(page)

        # One Back action only. Do not reload or force a login redirect.
        print(f"Before Back: {urlsplit(page.url).path}")
        page.go_back(wait_until="domcontentloaded")
        print(f"After Back: {urlsplit(page.url).path}")
        try:
            assert_access_denied(page)
        finally:
            print(f"Final route: {urlsplit(page.url).path}")