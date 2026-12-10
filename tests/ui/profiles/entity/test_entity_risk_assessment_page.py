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


    def test_risk_heading_and_client_id(self):
        self.entity.open_risk()
        client_heading = self.page.locator('h4.secondary-title').filter(has_text=re.compile('^\\s*Client ID:'))
        expect(client_heading).to_contain_text(self.client_id)

    def test_five_risk_groups_and_options(self):
        self.entity.open_risk()
        for title, options in self.entity.RISK_OPTIONS.items():
            group = self.entity.risk_group(title)
            expect(group).to_be_visible()
            for value in options:
                expect(group.locator(f'input[type="radio"][value="{value}"]')).to_have_count(1)
            expect(group.locator('input[type="radio"]')).to_have_count(len(options))

    def test_risk_radio_groups_are_independent(self):
        self.entity.open_risk()
        names = []
        for title in self.entity.RISK_OPTIONS:
            radios = self.entity.risk_group(title).locator('input[type="radio"]')
            group_names = radios.evaluate_all('(nodes) => [...new Set(nodes.map(n => n.name))]')
            assert len(group_names) == 1, f'{title} has mixed radio names'
            names.append(group_names[0])
        assert len(set(names)) == 5, 'Different risk factors share a radio group'

    def test_risk_summary_headers(self):
        self.entity.open_risk()
        expect(self.page.get_by_role('heading', name='Risk Assessment Summary')).to_be_visible()
        for header in ('Risk Factor', 'Attribute', 'Risk Score'):
            expect(self.entity.risk_tables.first.get_by_role('columnheader', name=header, exact=True)).to_be_visible()

    def test_risk_rating_ranges(self):
        self.entity.open_risk()
        rating_table = self.entity.risk_tables.nth(1)
        expect(rating_table).to_contain_text('16 and above')
        expect(rating_table).to_contain_text('6 to 15')
        expect(rating_table).to_contain_text('0 to 5')

    def test_risk_classification_matches_score(self):
        self.entity.open_risk()
        score_text = self.entity.risk_total_score.inner_text()
        score = int(score_text.strip())
        expected = 'Low' if score <= 5 else 'Medium' if score <= 15 else 'High'
        expect(self.entity.risk_classification).to_contain_text(expected)
