import pytest
from playwright.sync_api import expect, Error
from pages.profiles.entity.entityProfilePage import EntityProfilePage
from pages.homePage import HomePage

pytestmark = pytest.mark.ui

@pytest.mark.parametrize("tab", EntityProfilePage.TABS)
def test_positive_tab_navigation(entity_profile, tab):
    profile, ref = entity_profile
    profile.open_main_tab(tab)
    profile.assert_identity(ref)

def test_positive_identity_after_reload(entity_profile):
    profile, ref = entity_profile
    profile.page.reload(wait_until="domcontentloaded")
    expect(profile.tab("Documents")).to_be_visible(timeout=20000)
    profile.assert_identity(ref)
    expect(profile.page.get_by_text(ref, exact=True).first).to_be_visible(timeout=20000)

def test_negative_direct_access_after_logout(entity_profile):
    profile, ref = entity_profile
    page = profile.page
    protected = page.url
    HomePage(page).logout()
    try:
        page.goto(protected, wait_until="commit")
    except Error as exc:
        if "net::ERR_ABORTED" not in str(exc):
            raise
    expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
    expect(profile.tab("Documents")).to_be_hidden()
    expect(page.get_by_text(ref, exact=True).first).to_be_hidden()
