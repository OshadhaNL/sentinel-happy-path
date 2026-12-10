import re

from playwright.sync_api import Page, expect

from pages.screening.screeningPage import ScreeningPage
from pages.screening.screeningResultsPage import ScreeningResultsPage


class ScreeningExistingClientPage(ScreeningPage):

    CLIENT_ICONS = {
        "individual": "i.fa-user",
        "organization": "i.fa-building",
    }

    def __init__(self, page: Page):
        super().__init__(page)

    def cards_by_type(self, client_type):

        assert client_type in self.CLIENT_ICONS

        return self.client_cards.filter(
            has=self.page.locator(
                self.CLIENT_ICONS[client_type]
            )
        )

    def available_names(self, client_type):

        cards = self.cards_by_type(client_type)

        expect(self.client_cards.first).to_be_visible(
            timeout=30000
        )

        names = [
            name.strip()
            for name in cards.locator("p").all_text_contents()
            if name.strip()
        ]

        unique_names = [
            name
            for name in dict.fromkeys(names)
            if names.count(name) == 1
        ]

        print(
            f"{client_type}: "
            f"{len(unique_names)} uniquely identifiable clients"
        )

        return unique_names


    @property
    def connected_cards(self):
        return self.page.locator("main .screen-history-card:visible")

    @property
    def screened_matches_cards(self):
        return self.connected_cards.filter(has=self.page.locator(
            ".tag-z p", has_text=re.compile(r"^Screened\s*\([\d,]*[1-9][\d,]*\)$")))

    @property
    def client_name(self):
        return self.page.locator("main h4.secondary-title").filter(has_text="Client Name:").locator("span")

    @property
    def reference_id(self):
        return self.page.locator("main h4.secondary-title").filter(has_text="Ref ID:").locator("span")

    def assert_client(self, name):
        self.assert_loaded()
        expect(self.client_name).to_have_text(name, timeout=30000)
        expect(self.reference_id).to_have_text(re.compile(r"^SENTINEL\w+$"), timeout=30000)
        expect(self.page.get_by_text("Connected Party", exact=True)).to_be_visible()
        expect(self.single_tab).to_be_visible()
        expect(self.daily_tab).to_be_visible()

    def select_existing_client(self, client_type, name):
        card = self.cards_by_type(client_type).filter(
            has=self.page.locator("p", has_text=re.compile(rf"^\s*{re.escape(name)}\s*$")))
        expect(card).to_have_count(1, timeout=30000)
        card.click()
        self.assert_client(name)
        return self.reference_id.inner_text().strip()

    def open_existing_client(self, client_type, name):
        ref = self.select_existing_client(client_type, name)
        # Only open an existing screened party; never trigger a new screening.
        card = self.screened_matches_cards.first
        expect(card).to_be_visible(timeout=30000)
        party = card.locator("h6").inner_text().strip()
        assert party, "Screened party name is empty"
        total = int(re.search(r"\(([\d,]+)\)", card.locator(".tag-z p").inner_text()).group(1).replace(",", ""))
        expected = {}
        for label, category in (("Positive", "Positive Hits"), ("False", "False Hits"), ("Possible", "Possible Hits")):
            value = card.locator(".screen-history-card-footer p").filter(has_text=re.compile(rf"^\s*{label}:"))
            expected[category] = int(value.locator("b").inner_text().replace(",", "").strip())
        card.locator("h6").click()
        results = ScreeningResultsPage(self.page)
        results.assert_loaded(party)
        expect(results.summary).to_have_text(re.compile(rf"^\s*Showing\s+[\d,]+\s+matches\s+for\s+{re.escape(party)}\s*$", re.I))
        expect(self.client_name).to_have_text(name)
        expect(self.reference_id).to_have_text(ref)
        counts = results.wait_for_counts()
        assert results.count() == total, "Card total differs from results total"
        for category, value in expected.items():
            assert counts[category] == value, f"Card count differs for {category}"
        results.connected_party_name = party
        return results

    def return_to_group(self):
        results = ScreeningResultsPage(self.page)
        results.back.click()
        self.assert_loaded()
        expect(self.client_cards.first).to_be_visible(timeout=30000)
