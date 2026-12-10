from config.tenant_loader import tenant_text, tenant_data

import os
import re

import pytest
from playwright.sync_api import expect

from pages.login.loginPage import LoginPage

from pages.onboarding.mainOnboardingPage import (
    MainOnboardingPage,
)

from pages.onboarding.pendingOnboardingPage import (
    PendingOnboardingPage,
)


@pytest.fixture
def authenticated_onboarding_page(page, base_url):

    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")

    assert email, (
        "TEST_EMAIL is not configured"
    )

    assert password, (
        "TEST_PASSWORD is not configured"
    )

    login = LoginPage(page)

    login.open(base_url)

    login.enter_email(email)

    login.enter_password(password)

    login.click_login()

    expect(page).to_have_url(
        re.compile(
            tenant_text(r".*/nolimit/app/home/?$")
        ),
        timeout=45000,
    )

    return page


@pytest.fixture
def main_onboarding(authenticated_onboarding_page):

    onboarding = MainOnboardingPage(
        authenticated_onboarding_page
    )

    onboarding.open_from_sidebar()

    onboarding.open_new()

    return onboarding


@pytest.fixture
def pending_onboarding(authenticated_onboarding_page):

    onboarding = PendingOnboardingPage(
        authenticated_onboarding_page
    )

    onboarding.open_from_sidebar()

    onboarding.open_pending()

    return onboarding


@pytest.fixture(
    params=["individual", "entity"]
)
def client_type(request):
    return request.param


@pytest.fixture
def existing_client_name(client_type):

    env_var = (
        "EXISTING_INDIVIDUAL_NAME"
        if client_type == "individual"
        else "EXISTING_ENTITY_NAME"
    )

    return os.getenv(env_var, "").strip() or tenant_data('EXISTING_INDIVIDUAL_NAME', "oshadha")


@pytest.fixture
def analyst_pending(pending_onboarding):
    """Refresh analyst data before filter scenarios, not during a search."""
    pending_onboarding.page.reload(wait_until="domcontentloaded")
    pending_onboarding.assert_loaded()
    pending_onboarding.open_pending()
    return pending_onboarding
