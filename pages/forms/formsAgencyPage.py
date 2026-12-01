import re

from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class FormsAgencyPage(FormsCommonPage):

    AGENCY_TYPES = (
        "Open listing",
        "Sole agency",
        "Exclusive agency",
    )

    @property
    def agency_section(self):
        return self.part(6)

    @property
    def acknowledgement_section(self):
        box = self.agency_section.locator(
            ".header-box"
        ).filter(
            has=self.page.locator(
                ".header-box-label",
                has_text=re.compile(
                    r"Acknowledgement for sole and exclusive agency",
                    re.IGNORECASE,
                ),
            )
        )

        expect(box).to_have_count(1)

        return box

    def agency_checkbox(self, agency_type):
        assert agency_type in self.AGENCY_TYPES

        return self.checkbox(
            self.agency_section,
            agency_type,
        )

    def set_agency_type(self, agency_type, enabled=True):
        assert agency_type in self.AGENCY_TYPES

        self.set_checkbox(
            self.agency_section,
            agency_type,
            enabled,
        )

    def selected_agency_types(self):
        return [
            agency_type
            for agency_type in self.AGENCY_TYPES
            if self.agency_checkbox(
                agency_type
            ).is_checked()
        ]

    def set_continue_as_open_listing(self, agree=True):
        scope = self.acknowledgement_section

        selected = "Agree" if agree else "Do not agree"
        opposite = "Do not agree" if agree else "Agree"

        self.select_radio(scope, selected)

        expect(
            self.radio(scope, opposite)
        ).not_to_be_checked()

    def fill_client_acknowledgement(self, name):
        self.fill_field(
            self.acknowledgement_section,
            "Client acknowledgement – full name",
            name,
        )

    def fill_agent_acknowledgement(self, name):
        self.fill_field(
            self.acknowledgement_section,
            "Agent acknowledgement – full name",
            name,
        )

    def set_client_acknowledgement_date(self, value):
        self.set_date(
            self.acknowledgement_section,
            "Date",
            value,
            index=0,
        )

    def set_agent_acknowledgement_date(self, value):
        self.set_date(
            self.acknowledgement_section,
            "Date",
            value,
            index=1,
        )

    def assert_agency_options(self):
        for agency_type in self.AGENCY_TYPES:
            expect(
                self.agency_checkbox(agency_type)
            ).to_be_visible()

    def assert_acknowledgement_fields(self):
        scope = self.acknowledgement_section

        self.assert_field_visible(
            scope,
            "Client acknowledgement – full name",
        )

        self.assert_field_visible(
            scope,
            "Agent acknowledgement – full name",
        )

        expect(
            self.date_input(scope, "Date", index=0)
        ).to_be_visible()

        expect(
            self.date_input(scope, "Date", index=1)
        ).to_be_visible()

    def fill_agency_details(self, data):
        if "agency_type" in data:
            self.set_agency_type(
                data["agency_type"]
            )

        if "continue_open_listing" in data:
            self.set_continue_as_open_listing(
                data["continue_open_listing"]
            )

        if "client_name" in data:
            self.fill_client_acknowledgement(
                data["client_name"]
            )

        if "agent_name" in data:
            self.fill_agent_acknowledgement(
                data["agent_name"]
            )

        if "client_date" in data:
            self.set_client_acknowledgement_date(
                data["client_date"]
            )

        if "agent_date" in data:
            self.set_agent_acknowledgement_date(
                data["agent_date"]
            )