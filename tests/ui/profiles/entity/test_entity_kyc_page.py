import re
import pytest
from playwright.sync_api import expect
from pages.profiles.entity.entitySectionsPage import EntityProfileSectionsPage

@pytest.mark.ui
class TestEntityProfileSection:
    @pytest.fixture(autouse=True)
    def setup(self, entity_profile):
        profile, self.client_id = entity_profile
        self.page = profile.page
        self.entity = EntityProfileSectionsPage(self.page)


    def test_kyc_heading_and_client_id(self):
        self.entity.open_kyc()
        expect(self.entity.kyc_client_id).to_contain_text(self.client_id)

    def test_kyc_sections(self):
        self.entity.open_kyc()
        sections = ('SECTION 01 - KYC PROFILE OF THE CLIENT', 'SECTION 2 - Connected Parties')
        for name in sections:
            expect(self.page.get_by_role('heading', name=name)).to_be_visible()

    def test_kyc_field_labels(self):
        self.entity.open_kyc()
        for label in self.entity.KYC_FIELDS:
            locator = self.entity.kyc_form.locator('label').filter(has_text=re.compile(f'^\\s*{re.escape(label)}\\s*$'))
            expect(locator).to_be_visible()

    def test_kyc_text_inputs(self):
        self.entity.open_kyc()
        placeholders = ('Enter legal name', 'Select incorporated date', 'Enter incorporation number', 'Enter contact number', 'Enter email address', 'Enter AUD')
        for placeholder in placeholders:
            expect(self.page.get_by_placeholder(placeholder, exact=True)).to_be_visible()

    def test_kyc_textareas(self):
        self.entity.open_kyc()
        expect(self.page.get_by_placeholder('Enter the address here...', exact=True)).to_be_visible()
        expect(self.entity.kyc_form.locator('textarea[placeholder="Type here..."]')).to_have_count(2)

    def test_kyc_dropdowns(self):
        self.entity.open_kyc()
        expect(self.entity.kyc_form.locator('.ant-select')).to_have_count(2)

    def test_connected_party_table_columns(self):
        self.entity.open_kyc()
        table = self.entity.kyc_table
        expect(table).to_be_visible()
        for heading in self.entity.CONNECTED_PARTY_COLUMNS:
            expect(table.get_by_role('columnheader', name=heading, exact=True).first).to_be_visible()

    def test_kyc_buttons_without_submitting(self):
        self.entity.open_kyc()
        expect(self.page.get_by_role('button', name=re.compile('Add parent party\\s*$', re.I))).to_be_visible()
        expect(self.page.get_by_role('button', name='Save', exact=True)).to_be_visible()
