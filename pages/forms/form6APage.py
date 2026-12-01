from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class Form6APage(FormsCommonPage):

    FORM_TYPE = "Form 6A"

    DESCRIPTION = (
        "Appointment and reappointment of a "
        "property agent or auctioneer"
    )

    LICENSEE_TYPES = (
        "Real estate agent",
        "Property auctioneer",
    )

    def open_form(self):
        self.open_new_form()
        self.select_form_type(self.FORM_TYPE)
        self.assert_form6a_loaded()

    def assert_form6a_loaded(self):
        self.assert_form_loaded()

        assert self.selected_form_type() == self.FORM_TYPE

        expect(self.form_description).to_have_text(
            self.DESCRIPTION
        )

        expect(self.form_header).to_contain_text(
            "Commercial"
        )

        expect(self.form_header).to_contain_text(
            "industrial sales"
        )

        self.assert_effective_date()
        self.assert_government_logo()

    def assert_licensee_types(self):
        section = self.part(2)

        for label in self.LICENSEE_TYPES:
            expect(
                self.checkbox(section, label)
            ).to_be_visible()

        expect(
            section.get_by_role(
                "checkbox",
                name="Resident letting agent",
                exact=True,
            )
        ).to_have_count(0)

    def assert_residential_price_fields_absent(self):
        section = self.section_box(4, 3)

        expect(
            section.get_by_text(
                "Electronic listing search price from",
                exact=True,
            )
        ).to_have_count(0)

        expect(
            section.get_by_text(
                "Electronic listing search price to",
                exact=True,
            )
        ).to_have_count(0)

    def assert_service_available(self, service):
        expect(
            self.checkbox(
                self.section_box(4, 1),
                service,
            )
        ).to_be_visible()

    def assert_commercial_repairs_field(self, label):
        self.assert_field_visible(
            self.section_box(8, 2),
            label,
        )