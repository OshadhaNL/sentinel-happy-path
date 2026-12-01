import pytest
from playwright.sync_api import expect
from pages.forms.formsFunctionalPage import FormsFunctionalPage
from pages.homePage import HomePage
pytestmark = [pytest.mark.ui, pytest.mark.happy_path]

@pytest.mark.parametrize('form_type',['Form 6','Form 6A'])
def test_hp_009_form_draft_reopen(readonly_page, form_type):
    form = FormsFunctionalPage(readonly_page)
    form.open_from_sidebar()
    form.create_new_form(form_type)
    data = form.fill_minimum_client_details()
    address = form.unique_property_address()
    form.property_details.fill_address(address)
    success = readonly_page.get_by_text(
        "Property agent form saved successfully", exact=True
    ).filter(visible=True)
    expect(success).to_have_count(0, timeout=15000)
    form.save_draft()
    expect(success).to_be_visible(timeout=30000)
    print(f"{form_type}: draft save confirmed.")
    form.return_to_listing()
    print("Returned to Forms listing.")
    row = form.find_record_by_property_address(address)
    form.remember_generated_draft(row)
    form.open_record(row)
    form.clients.assert_client_details(data)
    form.property_details.assert_property_details({'address':address})
    print(f"{form_type}: reopened draft and verified saved client and property details.")
    HomePage(readonly_page).logout()
