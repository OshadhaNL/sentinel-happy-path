import pytest
from playwright.sync_api import expect
from pages.profiles.entity.entityDocumentsPage import EntityProfileDocumentsPage
pytestmark = pytest.mark.ui

@pytest.mark.parametrize("tab", ("Upload", "Verify", "Cabinets"))
def test_positive_document_tabs(entity_profile, tab):
    profile, ref = entity_profile
    docs = EntityProfileDocumentsPage(profile.page)
    docs.open_document_tab(tab)
    profile.assert_identity(ref)

@pytest.mark.parametrize("category", EntityProfileDocumentsPage.DOCUMENT_CATEGORIES)
def test_positive_category_controls(entity_profile, category):
    profile, ref = entity_profile
    docs = EntityProfileDocumentsPage(profile.page)
    docs.open_document_tab("Upload")
    docs.verify_category(category)
    profile.assert_identity(ref)

def test_positive_bulk_upload_controls(entity_profile):
    profile, ref = entity_profile
    EntityProfileDocumentsPage(profile.page).verify_upload_section()
    profile.assert_identity(ref)

def test_positive_cabinets_table(entity_profile):
    profile, ref = entity_profile
    docs = EntityProfileDocumentsPage(profile.page)
    docs.open_document_tab("Cabinets")
    expect(docs.cabinets_table).to_be_visible()
    profile.assert_identity(ref)
