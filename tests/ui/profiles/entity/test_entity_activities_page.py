import pytest
from playwright.sync_api import expect
from pages.profiles.entity.entityActivitiesPage import EntityActivitiesPage
pytestmark = pytest.mark.ui

@pytest.fixture
def activities(entity_profile):
    profile, ref = entity_profile
    activities = EntityActivitiesPage(profile.page)
    activities.open()
    profile.assert_identity(ref)
    return activities

def test_positive_headers(activities):
    activities.assert_table_headers()

def test_positive_search_controls(activities):
    expect(activities.search_input).to_be_visible()
    expect(activities.search_button).to_be_enabled()

def test_negative_nonexistent_search(activities):
    activities.search("QA-NO-MATCH-999999999999")
    activities.assert_empty_state()
    activities.clear_search()

def test_positive_export_dialog(activities):
    activities.open_export_modal()
    activities.close_export_modal()

def test_negative_empty_search_does_not_restore_add_transaction(activities):
    if not activities.table_rows.count():
        pytest.skip("Existing transaction history required")
    expect(activities.add_transaction_button()).to_be_hidden()
    activities.search("QA-NO-MATCH-999999999999")
    activities.assert_empty_state()
    expect(activities.add_transaction_button()).to_be_hidden()
