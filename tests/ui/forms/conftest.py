from config.tenant_loader import tenant_text, tenant_data
import os
import re

import pytest
from playwright.sync_api import expect

from pages.login.loginPage import LoginPage
from pages.forms.formsPage import FormsPage
from pages.forms.formsCommonPage import FormsCommonPage
from pages.forms.formsFunctionalPage import FormsFunctionalPage


@pytest.fixture
def forms_page(page, base_url):
    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")

    assert email, "TEST_EMAIL is not configured"
    assert password, "TEST_PASSWORD is not configured"

    login = LoginPage(page)

    login.open(base_url)
    login.enter_email(email)
    login.enter_password(password)
    login.click_login()

    expect(page).to_have_url(
        re.compile(tenant_text(r".*/nolimit/app/home/?$")),
        timeout=30000,
    )

    forms = FormsPage(page)
    forms.open_from_sidebar()

    return forms


@pytest.fixture(params=["Form 6", "Form 6A"])
def form_type(request):
    return request.param


@pytest.fixture
def new_form(forms_page, form_type):
    forms_page.open_new_form()

    form = FormsCommonPage(forms_page.page)
    form.select_form_type(form_type)
    form.assert_form_loaded()

    return form


@pytest.fixture
def functional_form(new_form):
    return FormsFunctionalPage(new_form.page)