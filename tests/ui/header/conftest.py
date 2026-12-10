from config.tenant_loader import tenant_text, tenant_data
import os
import re

import pytest

from urllib.parse import urlsplit
from playwright.sync_api import expect

from pages.login.loginPage import LoginPage
from pages.header.inviteClientPage import InviteClientPage

from tests.ui.header.invitation_test_data import (
    QA_ORIGIN,
    ALLOW_INVITATION_WRITES,
)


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

    login = LoginPage(page)

    login.open(base_url)
    login.enter_email(email)
    login.enter_password(password)
    login.click_login()

    expect(page).to_have_url(
        re.compile(tenant_text(r".*/nolimit/app/home/?$")),
        timeout=60000,
    )

    expect(
        page.get_by_role(
            "heading", name="Welcome", exact=True
        )
    ).to_be_visible(timeout=30000)

    print("Login successful.")
    print("Home page loaded successfully.")

    return page


@pytest.fixture
def invitation(readonly_page, review_origin):
    assert review_origin.rstrip("/") == QA_ORIGIN

    obj = InviteClientPage(
        readonly_page,
        review_origin,
    )

    obj.open()

    return obj


@pytest.fixture
def invite_form(invitation):
    invitation.open_form()
    return invitation


@pytest.fixture
def invitation_write(invitation, request):
    if not ALLOW_INVITATION_WRITES:
        pytest.skip("Invitation write tests are disabled.")

    workers = request.config.getoption(
        "numprocesses", default=0
    )

    if workers not in (0, None):
        pytest.skip(
            "Invitation write tests must run with -n 0."
        )

    return invitation


@pytest.fixture
def external_pages(browser):
    client_context = browser.new_context()

    if os.getenv("SENTINEL_NO_REAL_CAMERA") != "1":
        client_context.grant_permissions(["camera"], origin=QA_ORIGIN)

    client_page = client_context.new_page()
    mail_context = browser.new_context()

    try:
        yield mail_context.new_page(), client_page

    finally:
        mail_context.close()
        client_context.close()