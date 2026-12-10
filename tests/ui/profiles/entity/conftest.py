import os
import pytest
from playwright.sync_api import expect
from pages.profiles.profileNavigation import open_client_profile
from pages.profiles.entity.entityProfilePage import EntityProfilePage

@pytest.fixture
def entity_profile(page, base_url):
    ref = open_client_profile(page, base_url, "entity", os.getenv("TEST_ENTITY_PROFILE_ID") or None)
    profile = EntityProfilePage(page)
    expect(profile.tab("Documents")).to_be_visible(timeout=20000)
    profile.assert_identity(ref)
    return profile, ref
