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

        return list(dict.fromkeys(
            name.strip()
            for name in cards.locator("p").all_text_contents()
            if name.strip()
        ))

    def open_existing_client(self, client_type, name):

        cards = self.cards_by_type(client_type)

        card = cards.filter(
            has=self.page.locator(
                "p",
                has_text=re.compile(
                    rf"^\s*{re.escape(name)}\s*$"
                ),
            )
        )

        expect(card.first).to_be_visible(
            timeout=30000
        )

        card.first.click()

        results = ScreeningResultsPage(self.page)

        results.assert_loaded(name)

        expect(results.summary).to_have_text(
            re.compile(
                rf"^\s*Showing\s+[\d,]+\s+matches"
                rf"\s+for\s+{re.escape(name)}\s*$",
                re.I,
            ),
            timeout=30000,
        )

        results.wait_for_counts()

        return results

    def return_to_group(self):

        results = ScreeningResultsPage(self.page)

        results.back.click()

        self.assert_loaded()

        expect(self.client_cards.first).to_be_visible(
            timeout=30000
        )