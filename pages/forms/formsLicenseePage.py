from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class FormsLicenseePage(FormsCommonPage):

    TEXT_FIELDS = (
        "Trading name",
        "Licensee name",
        "Address",
        "Suburb",
        "Phone",
        "Fax",
        "Mobile",
        "Email address",
    )

    @property
    def licensee_section(self):
        return self.part(2)

    def licensee_type(self, label):
        return self.checkbox(
            self.licensee_section, label
        )

    def set_licensee_type(self, label, selected=True):
        self.set_checkbox(
            self.licensee_section,
            label,
            selected,
        )

    def fill_trading_name(self, value):
        self.fill_field(
            self.licensee_section,
            "Trading name",
            value,
        )

    def fill_licensee_name(self, value):
        self.fill_field(
            self.licensee_section,
            "Licensee name",
            value,
        )

    def fill_abn(self, value):
        self.fill_segmented(
            self.licensee_section,
            "ABN",
            value,
        )

    def fill_acn(self, value):
        self.fill_segmented(
            self.licensee_section,
            "ACN",
            value,
        )

    def fill_licence_number(self, value):
        self.fill_segmented(
            self.licensee_section,
            "Licence number",
            value,
        )

    def set_licence_expiry(self, value):
        self.set_date(
            self.licensee_section,
            "Licence expiry",
            value,
        )

    def clear_licence_expiry(self):
        self.clear_date(
            self.licensee_section,
            "Licence expiry",
        )

    def fill_licensee_details(self, data):
        scope = self.licensee_section

        for licensee_type in data.get(
            "licensee_types", []
        ):
            self.set_licensee_type(licensee_type)

        mapping = {
            "trading_name": "Trading name",
            "licensee_name": "Licensee name",
            "address": "Address",
            "suburb": "Suburb",
            "phone": "Phone",
            "fax": "Fax",
            "mobile": "Mobile",
            "email": "Email address",
        }

        for key, label in mapping.items():
            if key in data:
                self.fill_field(
                    scope, label, data[key]
                )

        segmented = {
            "abn": "ABN",
            "acn": "ACN",
            "licence_number": "Licence number",
            "state": "State",
            "postcode": "Postcode",
        }

        for key, label in segmented.items():
            if key in data:
                self.fill_segmented(
                    scope, label, data[key]
                )

        if "licence_expiry" in data:
            self.set_licence_expiry(
                data["licence_expiry"]
            )

    def assert_licensee_fields(self):
        scope = self.licensee_section

        for label in self.TEXT_FIELDS:
            self.assert_field_visible(scope, label)

        self.assert_segmented_count(
            scope, "ABN", 11
        )

        self.assert_segmented_count(
            scope, "ACN", 9
        )

        self.assert_segmented_count(
            scope, "State", 3
        )

        self.assert_segmented_count(
            scope, "Postcode", 4
        )

        expect(
            self.date_input(scope, "Licence expiry")
        ).to_be_visible()

    def assert_licensee_value(self, label, value):
        expect(
            self.field(
                self.licensee_section, label
            )
        ).to_have_value(str(value))