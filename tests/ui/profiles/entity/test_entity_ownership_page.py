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


    def test_ownership_subnavigation(self):
        self.entity.open_main_tab('Ownership')
        for name in ('Profiles', 'Ownership Structure', 'Ownership Chart'):
            expect(self.entity.subtab(name)).to_be_visible()
            self.entity.open_subtab(name)

    def test_client_id_read_only(self):
        self.entity.open_ownership()
        expect(self.entity.ownership_client_id).to_have_value(self.client_id)
        expect(self.entity.ownership_client_id).to_be_disabled()

    def test_entity_name_and_update_action(self):
        self.entity.open_ownership()
        expect(self.entity.ownership_entity_name).to_be_visible()
        expect(self.page.get_by_role('button', name=re.compile('Update\\s*$'))).to_be_visible()

    def test_existing_profiles_if_any(self):
        self.entity.open_ownership()

        cards = self.entity.profile_cards

        expect(cards.first).to_be_visible(timeout=15000)

        for index in range(cards.count()):
            card = cards.nth(index)

            expect(card).to_be_visible()

            assert card.inner_text().strip(), (
                f"Ownership profile card {index + 1} is empty."
            )

        print(f"Existing ownership profiles: {cards.count()}")

    def test_ownership_structure_canvas(self):
        self.entity.open_ownership('Ownership Structure')
        expect(self.entity.structure_canvas).to_be_visible(timeout=15000)

    def test_ownership_structure_controls(self):
        self.entity.open_ownership('Ownership Structure')
        icons = ('fa-search-plus', 'fa-search-minus', 'fa-times-circle', 'fa-compress')
        for icon in icons:
            expect(self.entity.structure_controls.locator(f'button:has(i.{icon})')).to_be_visible()

    def test_ownership_chart_search_and_exports(self):
        self.entity.open_ownership('Ownership Chart')
        expect(self.page.get_by_placeholder('Search by client ID or name', exact=True)).to_be_visible()
        for label in ('Download CSV', 'Download PDF'):
            expect(self.entity.ownership_chart.locator(f'button:has(img[alt="{label}"])')).to_be_visible()

    def test_ownership_chart_columns(self):
        self.entity.open_ownership('Ownership Chart')
        table = self.entity.ownership_chart.locator('.table-scroll-wrapper table')
        expect(table).to_be_visible()
        for heading in self.entity.OWNERSHIP_CHART_COLUMNS:
            expect(table.get_by_role('columnheader', name=heading, exact=True)).to_be_visible()
