from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class Form6Page(FormsCommonPage):

    FORM_TYPE = "Form 6"

    DESCRIPTION = (
        "Appointment and reappointment of a real estate "
        "agent, resident letting agent or auctioneer"
    )

    LICENSEE_TYPES = (
        "Real estate agent",
        "Resident letting agent",
        "Property auctioneer",
    )

    SERVICE_TYPES = (
        "Sale",
        "Purchase",
        "Letting / rent collection / management",
        "Auction",
        "Other",
    )

    def open_form(self):
        self.open_new_form()
        self.select_form_type(self.FORM_TYPE)
        self.assert_form6_loaded()

    def assert_form6_loaded(self):
        self.assert_form_loaded()

        assert self.selected_form_type() == self.FORM_TYPE

        expect(self.form_description).to_have_text(
            self.DESCRIPTION
        )

        expect(self.form_header).to_contain_text(
            "Residential sales and purchase"
        )

        self.assert_effective_date()
        self.assert_government_logo()

    def assert_licensee_types(self):
        section = self.part(2)

        for label in self.LICENSEE_TYPES:
            expect(
                self.checkbox(section, label)
            ).to_be_visible()

    def assert_service_types(self):
        section = self.section_box(4, 1)

        for label in self.SERVICE_TYPES:
            expect(
                self.checkbox(section, label)
            ).to_be_visible()

    def assert_electronic_price_fields(self):
        section = self.section_box(4, 3)

        self.assert_field_visible(
            section,
            "Electronic listing search price from",
        )

        self.assert_field_visible(
            section,
            "Electronic listing search price to",
        )

    def assert_residential_repairs_fields(self):
        section = self.section_box(8, 2)

        self.assert_field_visible(
            section,
            "Residential sales — repairs and maintenance limit",
        )

        self.assert_field_visible(
            section,
            "Property management — routine repairs limit",
        )

    def assert_termination_information(self):
        section = self.part(5)

        expect(section).to_contain_text(
            "Residential sales of 1 or 2 properties only"
        )

        expect(section).to_contain_text(
            "Open listing"
        )

        expect(section).to_contain_text(
            "Other fixed-term appointments"
        )

        expect(section).to_contain_text(
            "Continuing appointments"
        )