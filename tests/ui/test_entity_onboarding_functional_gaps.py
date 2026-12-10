"""Read-only Entity process navigation and logout regression (QA only)."""
from config.tenant_loader import tenant_text, tenant_data
import os
import re
from urllib.parse import urlsplit, parse_qs

import pytest
from playwright.sync_api import expect, Error as PlaywrightError
from pages.login.loginPage import LoginPage
from pages.homePage import HomePage
from pages.mainOnboardingPage import MainOnboardingPage
from pages.sidebarPage import SidebarPage
from pages.entitySectionsPage import EntitySectionsPage

pytestmark = pytest.mark.ui
HOST = tenant_text("sentinel-austrac-qa.northlark.com")
PROCESS = tenant_text("/nolimit/app/onboarding/entity/process")
FIRST = os.getenv("TEST_PENDING_ENTITY_FIRST_ID", tenant_data('TEST_PENDING_ENTITY_FIRST_ID', "SENTINEL05CFF463C269787"))
SECOND = os.getenv("TEST_PENDING_ENTITY_SECOND_ID", tenant_data('TEST_PENDING_ENTITY_SECOND_ID', "SENTINELFC20B9994EB545D"))
TABS = ("Documents", "Screening", "KYC Form", "Risk Assessment", "Ownership")

@pytest.fixture
def entity_gap_page(page, base_url):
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


def _matches(url, ref):
    u = urlsplit(str(url))
    return u.path.rstrip("/") == PROCESS and parse_qs(u.query).get("client") == [ref]


def _identity(entity, ref, tab="Documents"):
    expect(entity.heading).to_be_visible(timeout=20000)
    if tab == "Documents":
        expect(entity.reference_id).to_have_text(ref, timeout=20000)
    elif tab == "KYC Form":
        expect(entity.kyc_client_id).to_have_text(
            re.compile(rf"^\s*Client ID:\s*{re.escape(ref)}\s*$"), timeout=20000
        )
    assert urlsplit(entity.page.url).hostname == HOST
    assert _matches(entity.page.url, ref), "Wrong entity process URL"


def _reopen(page, ref):
    assert re.fullmatch(r"SENTINEL[A-Za-z0-9]+", ref)
    assert urlsplit(page.url).hostname == HOST
    main = MainOnboardingPage(page)
    SidebarPage(page).navigate_to("Onboarding")
    expect(main.heading).to_be_visible(timeout=20000)
    main.open_pending()
    expect(main.table).to_be_visible(timeout=20000)
    main.search.fill(ref)
    main.search_button.click()
    main.wait_for_reference_search(ref, timeout_ms=30000)
    link = main.table.locator("td:first-child a.table-link").filter(has_text=re.compile(rf"^\s*{re.escape(ref)}\s*$"))
    row = main.rows.filter(has=page.get_by_role("link", name=ref, exact=True))
    expect(row).to_have_count(1, timeout=20000)
    expect(row.locator("td").nth(2)).to_have_text(re.compile(r"^\s*entity\s*$", re.I))
    expect(link).to_have_count(1)
    expect(row.get_by_role("link", name=ref, exact=True)).to_be_visible()
    href = link.get_attribute("href")
    assert href and _matches(href, ref), "Wrong entity link"
    assert urlsplit(href).hostname in (None, HOST), "Unexpected entity link host"
    link.click()
    page.wait_for_url(lambda url: _matches(url, ref), wait_until="commit", timeout=30000)
    entity = EntitySectionsPage(page)
    entity.verify_page_loaded()
    _identity(entity, ref)
    print(f"Reopened exact pending entity: {ref}")
    return entity


def _open(entity, tab, ref):
    entity.open_main_tab(tab)
    _identity(entity, ref, tab)
    if tab == "KYC Form":
        expect(entity.kyc_heading).to_be_visible(timeout=15000)
    elif tab == "Risk Assessment":
        expect(entity.risk_title).to_be_visible(timeout=15000)
    elif tab == "Screening":
        expect(entity.subtab("Single Screening")).to_be_visible(timeout=15000)
    elif tab == "Ownership":
        expect(entity.subtab("Profiles")).to_be_visible(timeout=15000)


def test_positive_entity_gap_resume_exact_pending_client(entity_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, = pending_refs(entity_gap_page, "entity", 1) if active() else (FIRST,)
    entity = _reopen(entity_gap_page, runtime_first)
    entity.verify_main_navigation()
    _open(entity, "Documents", runtime_first)


def test_negative_entity_gap_pending_navigation_isolation(entity_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, runtime_second = pending_refs(entity_gap_page, "entity", 2) if active() else (FIRST, SECOND)
    assert runtime_first != runtime_second, "Two distinct QA entities required"
    for ref in (runtime_first, runtime_second, runtime_first):
        entity = _reopen(entity_gap_page, ref)
        _open(entity, "KYC Form", ref)


def test_positive_entity_gap_tab_roundtrip_identity(entity_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, = pending_refs(entity_gap_page, "entity", 1) if active() else (FIRST,)
    entity = _reopen(entity_gap_page, runtime_first)
    for tab in (*TABS, "Documents"):
        _open(entity, tab, runtime_first)


@pytest.mark.parametrize("tab", TABS)
def test_negative_entity_gap_process_access_after_logout(entity_gap_page, tab):
    from config.dynamic_data import pending_refs, active
    runtime_first, = pending_refs(entity_gap_page, "entity", 1) if active() else (FIRST,)
    page = entity_gap_page
    entity = _reopen(page, runtime_first)
    _open(entity, tab, runtime_first)
    protected_url = page.url
    HomePage(page).logout()
    login_url = re.compile(tenant_text(r"/nolimit/login/?(?:\?.*)?$"))
    expect(page).to_have_url(login_url, timeout=30000)
    try:
        page.goto(protected_url, wait_until="commit")
    except PlaywrightError as exc:
        if "net::ERR_ABORTED" not in str(exc):
            raise
        # A redirect may abort the protected navigation; assertions below remain mandatory.
    expect(page).to_have_url(login_url, timeout=30000)
    expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
    expect(entity.heading).to_be_hidden()
    expect(entity.main_tabs).to_have_count(0)
