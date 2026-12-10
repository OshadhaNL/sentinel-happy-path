"""QA-only listing transitions and unsent invitation draft checks."""
from config.tenant_loader import tenant_text, tenant_data
import os
import re
from urllib.parse import urlsplit
from uuid import uuid4
import pytest
from playwright.sync_api import expect
from pages.login.loginPage import LoginPage
from pages.homePage import HomePage
from pages.sidebarPage import SidebarPage
from pages.mainOnboardingPage import MainOnboardingPage
from pages.profiles.profilesPage import ProfilesPage
from pages.header.headerPage import HeaderPage

pytestmark = pytest.mark.ui
HOST = tenant_text("sentinel-austrac-qa.northlark.com")
FIRST = os.getenv("TEST_PENDING_ENTITY_FIRST_ID", tenant_data('TEST_PENDING_ENTITY_FIRST_ID', "SENTINEL05CFF463C269787"))
SECOND = os.getenv("TEST_PENDING_ENTITY_SECOND_ID", tenant_data('TEST_PENDING_ENTITY_SECOND_ID', "SENTINELFC20B9994EB545D"))
@pytest.fixture
def listing_gap_page(page, base_url):
    assert urlsplit(base_url).hostname == HOST, "QA only"
    email, password = os.getenv("TEST_EMAIL"), os.getenv("TEST_PASSWORD")
    assert email and password, "Existing login configuration required"
    login = LoginPage(page)
    login.open(base_url)
    login.enter_email(email)
    login.enter_password(password)
    login.click_login()
    expect(page).to_have_url(re.compile(tenant_text(r"/nolimit/app/home/?$")), timeout=45000)
    return page


def _pending(page):
    main = MainOnboardingPage(page)
    SidebarPage(page).navigate_to("Onboarding")
    expect(main.heading).to_be_visible(timeout=20000)
    main.open_pending()
    expect(main.table).to_be_visible(timeout=20000)
    return main


def _exact(rows, ref):
    expect(rows).to_have_count(1, timeout=30000)
    expect(rows.locator("td").nth(0)).to_have_text(ref, timeout=30000)
    expect(rows.locator("td").nth(2)).to_have_text(re.compile(r"^\s*(Individual|Entity)\s*$", re.I))


def _pending_search(main, ref):
    main.search.fill(ref)
    main.search_button.click()
    main.wait_for_reference_search(ref, timeout_ms=30000)
    _exact(main.rows, ref)


def test_negative_pending_search_switch_no_stale_rows(listing_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, runtime_second = pending_refs(listing_gap_page, "entity", 2) if active() else (FIRST, SECOND)
    assert runtime_first != runtime_second
    main = _pending(listing_gap_page)
    for ref in (runtime_first, runtime_second, runtime_first):
        _pending_search(main, ref)
        expect(main.rows.locator("td").nth(2)).to_have_text(re.compile(r"^Entity$", re.I))


def test_negative_pending_listing_access_after_logout(listing_gap_page):
    page = listing_gap_page
    main = _pending(page)
    _pending_search(main, FIRST)
    protected = page.url
    HomePage(page).logout()
    page.goto(protected, wait_until="domcontentloaded")
    expect(page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:\?.*)?$")), timeout=30000)
    expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
    expect(main.search).to_be_hidden()
    expect(main.rows).to_have_count(0)


def _profiles(page):
    p = ProfilesPage(page)
    SidebarPage(page).navigate_to("Profiles")
    expect(p.heading).to_be_visible(timeout=20000)
    p.select_all_files()
    return p


def test_negative_profiles_search_switch_no_stale_rows(listing_gap_page):
    p = _profiles(listing_gap_page)
    records = p.get_current_page_records()
    ids = list(dict.fromkeys(r["client_id"] for r in records))
    assert len(ids) >= 2, "Need two existing profiles on first All Files page"
    for ref in (ids[0], ids[1], ids[0]):
        p.perform_search(ref)
        _exact(p.rows, ref)
        p.wait_for_search_to_settle()
        _exact(p.rows, ref)


def test_negative_profiles_listing_access_after_logout(listing_gap_page):
    page = listing_gap_page
    p = _profiles(page)
    expect(p.rows.first).to_be_visible(timeout=20000)
    protected = page.url
    HomePage(page).logout()
    page.goto(protected, wait_until="domcontentloaded")
    expect(page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:\?.*)?$")), timeout=30000)
    expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
    expect(p.heading).to_be_hidden()
    expect(p.rows).to_have_count(0)


@pytest.mark.parametrize("kind", ["Individual", "Entity"])
def test_negative_invitation_unsent_draft_after_reload(listing_gap_page, kind):
    page = listing_gap_page
    h = HeaderPage(page)
    h.open_invitation()
    email = f"qa-draft-{uuid4().hex}@example.com"
    if kind == "Individual":
        h.fill_individual("QA", "Draft", email, role="Seller")
    else:
        h.fill_entity("QA Draft Entity", email, role="Seller")
    expect(h.email).to_have_value(email)
    page.reload(wait_until="domcontentloaded")
    expect(page).to_have_url(re.compile(tenant_text(r"/nolimit/app/home/?$")), timeout=30000)
    expect(h.invite_modal).to_have_count(0, timeout=30000)
    h.open_invitation()
    h.select_client_type(kind)
    expect(h.email).to_have_value("")
    if kind == "Individual":
        expect(h.first_name).to_have_value("")
        expect(h.last_name).to_have_value("")
    else:
        expect(h.company_name).to_have_value("")
    expect(h.get_selected_role()).to_have_count(0)
    h.cancel_invitation()
