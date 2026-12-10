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


    def test_screening_tabs(self):
        self.entity.open_screening()
        for name in ('Single Screening', 'Daily Screening'):
            expect(self.entity.subtab(name)).to_be_visible()
        self.entity.open_subtab('Daily Screening')
        self.entity.open_subtab('Single Screening')

    def test_organization_is_selected(self):
        self.entity.open_screening()
        expect(self.entity.screening_organization).to_be_checked()
        expect(self.entity.screening_individual).not_to_be_checked()

    def test_organization_name_field(self):
        self.entity.open_screening()
        expect(self.page.get_by_placeholder('Enter organisation name', exact=True)).to_be_visible()

    def test_registered_country_selector(self):
        self.entity.open_screening()
        expect(self.page.locator('.ant-select').first).to_be_visible()

    def test_analyze_action_available(self):
        self.entity.open_screening()
        expect(self.page.get_by_role('button', name=re.compile('Analyze\\s*$'))).to_be_visible()

    def test_ongoing_screening_checkbox(self):
        self.entity.open_screening()
        expect(self.entity.screening_ongoing).to_have_count(1)

    def test_connected_party_and_history(self):
        self.entity.open_screening()
        expect(self.page.get_by_role('heading', name='Connected Party', exact=True)).to_be_visible()
        expect(self.entity.screening_history).to_be_visible()
