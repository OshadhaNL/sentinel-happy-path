"""Read-only entity profile, onboarding documents and risk regression (QA only)."""
from config.tenant_loader import tenant_text, tenant_data
import os
import re
from urllib.parse import urlsplit, parse_qs

import pytest
from playwright.sync_api import expect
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



from pages.profiles.profilesPage import ProfilesPage
from pages.entityDocumentsPage import EntityDocumentsPage


def _profile(page):
    profiles = ProfilesPage(page)
    SidebarPage(page).navigate_to("Profiles")
    expect(profiles.heading).to_be_visible(timeout=20000)
    profiles.select_all_files()
    for _ in range(10):
        for record in profiles.get_current_page_records():
            if record["type"].casefold() != "entity":
                continue
            ref = record["client_id"]
            row = profiles.rows.filter(has=page.get_by_role("link", name=ref, exact=True))
            expect(row).to_have_count(1)
            link = row.get_by_role("link", name=ref, exact=True)
            href = link.get_attribute("href") or ""
            assert urlsplit(href).hostname in (None, HOST)
            assert _profile_matches(href, ref), "Incorrect entity profile link"
            link.click()
            page.wait_for_url(lambda url: _profile_matches(url, ref), timeout=30000)
            _profile_identity(page, ref)
            print(f"Opened entity profile: {ref}")
            return ref
        if profiles.pagination_disabled("next"):
            break
        profiles.navigate_page("next")
    pytest.fail("No entity profile found within first ten All Files pages; fixture unavailable")


def _profile_matches(url, ref):
    u = urlsplit(str(url))
    return (u.path.rstrip("/") == tenant_text("/nolimit/app/profiles/entity/process")
            and parse_qs(u.query).get("client") == [ref])


def _profile_identity(page, ref):
    assert urlsplit(page.url).hostname == HOST
    assert _profile_matches(page.url, ref)
    expect(page.get_by_text(ref, exact=True).first).to_be_visible(timeout=20000)


def test_positive_entity_profile_exact_identity_after_reload(entity_gap_page):
    page = entity_gap_page
    ref = _profile(page)
    page.reload(wait_until="domcontentloaded")
    _profile_identity(page, ref)


def test_negative_entity_profile_direct_access_after_logout(entity_gap_page):
    page = entity_gap_page
    ref = _profile(page)
    protected = page.url
    HomePage(page).logout()
    page.goto(protected, wait_until="domcontentloaded")
    expect(page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:\?.*)?$")), timeout=30000)
    expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
    expect(page.get_by_text(ref, exact=True).first).to_be_hidden()


def _document_snapshot(page, ref):
    d = EntityDocumentsPage(page)
    d.verify_upload_section()
    _identity(d, ref)
    assert len(d.DOCUMENT_CATEGORIES) == 8, "Install existing Trust Deed category fix first"
    for category in d.DOCUMENT_CATEGORIES:
        d.verify_category(category)
    return tuple(d.category_card(category).get_by_role("button", name=category, exact=True).inner_text().strip() for category in d.DOCUMENT_CATEGORIES)


def test_positive_entity_documents_upload_roundtrip(entity_gap_page):
    page = entity_gap_page
    e = _reopen(page, FIRST)
    before = _document_snapshot(page, FIRST)
    _open(e, "KYC Form", FIRST)
    _open(e, "Documents", FIRST)
    assert _document_snapshot(page, FIRST) == before


def test_positive_entity_documents_upload_reload(entity_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, = pending_refs(entity_gap_page, "entity", 1) if active() else (FIRST,)
    page = entity_gap_page
    _reopen(page, runtime_first)
    before = _document_snapshot(page, runtime_first)
    page.reload(wait_until="domcontentloaded")
    assert _document_snapshot(page, runtime_first) == before


def _risk_snapshot(e, ref):
    _open(e, "Risk Assessment", ref)
    expect(e.risk_total_score).to_have_text(re.compile(r"^\s*\d+\s*$"), timeout=20000)
    expect(e.risk_classification).to_be_visible(timeout=20000)
    previous = None
    stable = 0
    for _ in range(60):
        choices = tuple(tuple(e.risk_group(title).locator('input[type="radio"]:checked').evaluate_all('(els) => els.map(el => el.value)')) for title in e.RISK_OPTIONS)
        score = int(e.risk_total_score.inner_text().strip())
        rating = " ".join(e.risk_classification.inner_text().split())
        current = (choices, score, rating)
        stable = stable + 1 if current == previous else 0
        if stable >= 8:
            for selected, allowed in zip(choices, e.RISK_OPTIONS.values()):
                assert len(selected) <= 1 and all(v in allowed for v in selected)
            expected = "Low" if score <= 5 else "Medium" if score <= 15 else "High"
            assert rating == f"Risk Classification: {expected}"
            return current
        previous = current
        e.page.wait_for_timeout(250)
    pytest.fail("Risk state did not stabilize")


def test_positive_entity_risk_saved_state_after_reload(entity_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, = pending_refs(entity_gap_page, "entity", 1) if active() else (FIRST,)
    page = entity_gap_page
    e = _reopen(page, runtime_first)
    before = _risk_snapshot(e, runtime_first)
    page.reload(wait_until="domcontentloaded")
    assert _risk_snapshot(e, runtime_first) == before


def test_negative_entity_risk_state_after_client_switch(entity_gap_page):
    from config.dynamic_data import pending_refs, active
    runtime_first, runtime_second = pending_refs(entity_gap_page, "entity", 2) if active() else (FIRST, SECOND)
    page = entity_gap_page
    assert runtime_first != runtime_second
    before = _risk_snapshot(_reopen(page, runtime_first), runtime_first)
    _risk_snapshot(_reopen(page, runtime_second), runtime_second)
    assert _risk_snapshot(_reopen(page, runtime_first), runtime_first) == before
