"""Additional process-level checks; no camera capture or existing client writes."""
from config.tenant_loader import tenant_text, tenant_data
import re
import os
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

import pytest
from playwright.sync_api import expect
from pages.onboarding.mainOnboardingPage import MainOnboardingPage
from pages.individualOnboardingPage import IndividualOnboardingPage
from pages.clientReusePage import ClientReusePage
from pages.homePage import HomePage
from pages.login.loginPage import LoginPage

pytestmark = pytest.mark.ui
QA_HOST = tenant_text('sentinel-austrac-qa.northlark.com')
PENDING_FIRST = os.getenv('TEST_PENDING_INDIVIDUAL_FIRST_ID', tenant_data('TEST_PENDING_INDIVIDUAL_FIRST_ID', 'SENTINEL95F7DAF6A5C8236'))
PENDING_SECOND = os.getenv('TEST_PENDING_INDIVIDUAL_SECOND_ID', tenant_data('TEST_PENDING_INDIVIDUAL_SECOND_ID', 'SENTINELFC6C943EE05BFB7'))


@pytest.fixture
def authenticated_gap_page(page, base_url):
    assert urlsplit(base_url).hostname == QA_HOST, 'QA-only execution'
    email = os.getenv('TEST_EMAIL')
    password = os.getenv('TEST_PASSWORD')
    assert email and password, 'Existing TEST_EMAIL and TEST_PASSWORD configuration required'
    login = LoginPage(page)
    login.open(base_url)
    login.enter_email(email)
    login.enter_password(password)
    login.click_login()
    expect(page).to_have_url(re.compile(tenant_text(r'/nolimit/app/home/?$')), timeout=45000)
    return page


def _assert_identity(page, ref):
    expect(page.get_by_role('heading', name='Individual Onboarding', exact=True)).to_be_visible(timeout=30000)
    url = urlsplit(page.url)
    assert url.hostname == QA_HOST
    assert url.path.rstrip('/') == tenant_text('/nolimit/app/onboarding/individual/process')
    assert parse_qs(url.query).get('client') == [ref]


def _create(page):
    assert urlsplit(page.url).hostname == QA_HOST, 'QA-only client creation'
    main = MainOnboardingPage(page)
    main.open_from_sidebar()
    main.open_new()
    ref = main.create_client('individual', main.unique_name('Individual'), role='Seller')
    assert re.fullmatch(r'SENTINEL[A-Za-z0-9]+', ref)
    form = IndividualOnboardingPage(page)
    form.verify_page_loaded()
    _assert_identity(page, ref)
    print(f'Fresh QA process reference (not necessarily persisted): {ref}')
    return ref, form


def _reopen(page, ref):
    ClientReusePage(page).reopen_pending_individual(ref)
    _assert_identity(page, ref)
    return IndividualOnboardingPage(page)


def _back_to_pending(page):
    form = IndividualOnboardingPage(page)
    expect(form.back_button).to_be_visible()
    form.back_button.click()
    expect(page).to_have_url(
        re.compile(tenant_text(r'^https://sentinel-austrac-qa\.northlark\.com/nolimit/app/onboarding/?\?step=pending$')),
        timeout=15000,
    )
    expect(page.get_by_role('heading', name='Onboarding', exact=True)).to_be_visible()
    expect(page.get_by_role('textbox', name='Search by Reference ID or Client name')).to_be_visible()


@pytest.mark.parametrize(
    'document_type, requires_back',
    [
        pytest.param('Passport', False, id='passport'),
        pytest.param('Driver Licence', True, id='driver-licence'),
        pytest.param('Proof of Age Card', True, id='proof-of-age'),
    ],
)
def test_verification_stages_expected_document_sides(
    authenticated_gap_page, document_type, requires_back
):
    ref, form = _create(authenticated_gap_page)
    samples = Path(__file__).resolve().parents[2] / 'test_data'
    front_image = samples / 'doc-front.jpg'
    form.select_document_type(document_type)
    form.verify_only_document_type_selected(document_type)
    form.upload_document_front(front_image)
    form.verify_document_front_uploaded(front_image.name)

    if requires_back:
        back_image = samples / 'doc-back.jpg'
        expect(form.document_back_heading).to_be_visible()
        form.upload_document_back(back_image)
        form.verify_document_back_uploaded(back_image.name)
    else:
        expect(form.document_back_heading).to_be_hidden()
        expect(form.document_back_uploaded_file).to_have_count(0)

    _assert_identity(authenticated_gap_page, ref)


def test_positive_individual_gap_resume_exact_pending_client(authenticated_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, = pending_refs(authenticated_gap_page, "individual", 1) if active() else (PENDING_FIRST,)
    page = authenticated_gap_page
    ref = runtime_first
    reopened = _reopen(page, ref)
    reopened.verify_all_tabs()
    reopened.open_tab('Verification')
    reopened.verify_active_tab('Verification')
    _assert_identity(page, ref)


def test_negative_individual_gap_pending_client_navigation_isolation(authenticated_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, runtime_second = pending_refs(authenticated_gap_page, "individual", 2) if active() else (PENDING_FIRST, PENDING_SECOND)
    page = authenticated_gap_page
    first, second = runtime_first, runtime_second
    assert first != second, "Two distinct pending clients required"
    _reopen(page, first).open_tab('KYC Form')
    _assert_identity(page, first)
    _back_to_pending(page)
    _reopen(page, second).open_tab('KYC Form')
    _assert_identity(page, second)
    _back_to_pending(page)
    _reopen(page, first)
    _assert_identity(page, first)


@pytest.mark.parametrize('tab', ['Verification', 'KYC Form', 'Risk Assessment'])
def test_negative_individual_gap_process_access_after_logout(authenticated_gap_page, tab):
    page = authenticated_gap_page
    ref, form = _create(page)
    form.open_tab(tab)
    form.verify_active_tab(tab)
    _assert_identity(page, ref)
    protected_url = page.url
    HomePage(page).logout()
    login_url = re.compile(tenant_text(r'/nolimit/login/?(?:\?.*)?$'))
    expect(page).to_have_url(login_url, timeout=30000)
    page.goto(protected_url, wait_until='domcontentloaded')
    expect(page).to_have_url(login_url, timeout=30000)
    expect(page.get_by_role('heading', name='Log in', exact=True)).to_be_visible(timeout=30000)
    expect(page.get_by_role('heading', name='Individual Onboarding', exact=True)).to_be_hidden()
    expect(page.locator('aside.sidebar')).to_be_hidden()
