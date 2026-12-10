from config.tenant_loader import tenant_text, tenant_data
import os
import re

import pytest

from urllib.parse import urlsplit
from playwright.sync_api import expect

from pages.login.loginPage import LoginPage


@pytest.fixture(scope="session")
def review_origin(base_url):

    parts = urlsplit(base_url)

    return f"{parts.scheme}://{parts.netloc}"


@pytest.fixture
def readonly_page(page, base_url):

    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")

    assert email, "TEST_EMAIL is required."
    assert password, "TEST_PASSWORD is required."

    login_page = LoginPage(page)

    login_page.open(base_url)
    login_page.enter_email(email)
    login_page.enter_password(password)
    login_page.click_login()

    expect(page).to_have_url(
        re.compile(tenant_text(r".*/nolimit/app/home/?$")),
        timeout=60000,
    )

    expect(
        page.get_by_role(
            "heading",
            name="Welcome",
            exact=True,
        )
    ).to_be_visible(timeout=30000)

    print("Login successful.")
    print("Home page loaded successfully.")

    return page