"""Read-only QA settings regression; no Save or Change Password actions."""
from config.tenant_loader import tenant_text, tenant_data
import os
import re
from urllib.parse import urlsplit
from uuid import uuid4
import pytest
from playwright.sync_api import expect
from pages.login.loginPage import LoginPage
from pages.homePage import HomePage
from pages.settings.settingsPage import SettingsPage
from pages.settings.accessControlPage import AccessControlPage
from pages.settings.profileSettingsPage import ProfileSettingsPage
from pages.settings.configPage import ConfigPage
from pages.settings.activityLogsPage import ActivityLogsPage

pytestmark = pytest.mark.ui
HOST = tenant_text("sentinel-austrac-qa.northlark.com")
@pytest.fixture
def settings_gap_page(page, base_url):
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


def _origin(page):
    u = urlsplit(page.url)
    return f"{u.scheme}://{u.netloc}"


def _profile(page):
    p = ProfileSettingsPage(page)
    p.open(_origin(page))
    expect(p.email_input).to_have_value(os.environ["TEST_EMAIL"], timeout=30000)
    expect(p.username_input).to_have_value(re.compile(r"\S"), timeout=30000)
    return p


def _profile_fields(p):
    return (p.email_input, p.username_input, p.first_name_input, p.last_name_input)


def test_positive_profile_settings_identity_reload(settings_gap_page):
    p = _profile(settings_gap_page)
    original = [f.input_value() for f in _profile_fields(p)]
    settings_gap_page.reload(wait_until="domcontentloaded")
    expect(p.heading).to_be_visible(timeout=30000)
    for field, value in zip(_profile_fields(p), original):
        expect(field).to_have_value(value, timeout=30000)


def test_negative_profile_settings_unsaved_name_reload(settings_gap_page):
    p = _profile(settings_gap_page)
    original = p.first_name_input.input_value()
    draft = "QA Draft " + uuid4().hex[:8]
    p.first_name_input.fill(draft)
    expect(p.first_name_input).to_have_value(draft)
    settings_gap_page.reload(wait_until="domcontentloaded")
    expect(p.email_input).to_have_value(os.environ["TEST_EMAIL"], timeout=30000)
    expect(p.first_name_input).to_have_value(original, timeout=30000)


def test_negative_profile_settings_password_draft_reload(settings_gap_page):
    p = _profile(settings_gap_page)
    fields = (p.old_password_input, p.new_password_input, p.confirm_password_input)
    for field in fields:
        expect(field).to_have_value("")
        field.fill("QA-Draft-NotARealPassword-123!")
        expect(field).to_have_value("QA-Draft-NotARealPassword-123!")
    settings_gap_page.reload(wait_until="domcontentloaded")
    expect(p.email_input).to_have_value(os.environ["TEST_EMAIL"], timeout=30000)
    for field in fields:
        expect(field).to_have_value("")


@pytest.mark.parametrize("module", ["Profile Settings", "Config"])
def test_negative_settings_direct_access_after_logout(settings_gap_page, module):
    page = settings_gap_page
    settings = SettingsPage(page, _origin(page))
    settings.open(module)
    protected = page.url
    HomePage(page).logout()
    page.goto(protected, wait_until="domcontentloaded")
    expect(page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:\?.*)?$")), timeout=30000)
    expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
    expect(page.get_by_role("heading", name=module, exact=True)).to_be_hidden()


def test_positive_access_control_table_schema_roundtrip(settings_gap_page):
    a = AccessControlPage(settings_gap_page, _origin(settings_gap_page))
    a.open()
    a.open_user_management()
    users = a.headers()
    a.open_invite_client()
    invites = a.headers()
    assert users and invites and users != invites
    a.open_user_management()
    assert a.headers() == users
    a.open_invite_client()
    assert a.headers() == invites


def test_positive_config_state_after_navigation(settings_gap_page):
    page = settings_gap_page
    origin = _origin(page)
    c = ConfigPage(page)
    c.open(origin)
    switches = {label: c.get_switch_state(label) for label in c.SWITCHES}
    invitation = c.read_invitation_settings()
    SettingsPage(page, origin).open("Profile Settings")
    c.open(origin)
    for label, state in switches.items():
        c.assert_switch_state(label, state)
    assert c.read_invitation_settings() == invitation


def test_negative_activity_client_search_switch(settings_gap_page):
    a = ActivityLogsPage(settings_gap_page, _origin(settings_gap_page))
    a.open()
    a.require_records()
    ids = []
    for _ in range(10):
        for record in a.records():
            ref = record["client_id"].strip()
            if ref.upper().startswith("SENTINEL") and ref not in ids:
                ids.append(ref)
        if len(ids) >= 2 or a.next_button.is_disabled():
            break
        a.go_next()
    assert len(ids) >= 2, "Need two distinct client IDs in first ten Activity Logs pages"
    for ref in (ids[0], ids[1], ids[0]):
        a.search(ref)
        a.assert_client_id_results(ref)
        records = a.records()
        assert records and all(ref.casefold() == r["client_id"].strip().casefold() for r in records)
