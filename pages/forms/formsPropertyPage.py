from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class FormsPropertyPage(FormsCommonPage):

    TEXT_FIELDS = (
        "Description",
        "Address",
        "Suburb",
        "Lot",
        "Plan",
        "Title reference",
    )

    @property
    def property_section(self):
        return self.part(3)

    def fill_description(self, value):
        self.fill_field(
            self.property_section,
            "Description",
            value,
        )

    def fill_address(self, value):
        self.fill_field(
            self.property_section,
            "Address",
            value,
        )

    def fill_suburb(self, value):
        self.fill_field(
            self.property_section,
            "Suburb",
            value,
        )

    def fill_state(self, value):
        self.fill_segmented(
            self.property_section,
            "State",
            value,
        )

    def fill_postcode(self, value):
        self.fill_segmented(
            self.property_section,
            "Postcode",
            value,
        )

    def fill_lot(self, value):
        self.fill_field(
            self.property_section,
            "Lot",
            value,
        )

    def fill_plan(self, value):
        self.fill_field(
            self.property_section,
            "Plan",
            value,
        )

    def fill_title_reference(self, value):
        self.fill_field(
            self.property_section,
            "Title reference",
            value,
        )

    def fill_property_details(self, data):
        scope = self.property_section

        mapping = {
            "description": "Description",
            "address": "Address",
            "suburb": "Suburb",
            "lot": "Lot",
            "plan": "Plan",
            "title_reference": "Title reference",
        }

        for key, label in mapping.items():
            if key in data:
                self.fill_field(
                    scope, label, data[key]
                )

        if "state" in data:
            self.fill_state(data["state"])

        if "postcode" in data:
            self.fill_postcode(data["postcode"])

    def assert_property_fields(self):
        scope = self.property_section

        for label in self.TEXT_FIELDS:
            self.assert_field_visible(scope, label)

        self.assert_segmented_count(
            scope, "State", 3
        )

        self.assert_segmented_count(
            scope, "Postcode", 4
        )

    def clear_property_details(self):
        scope = self.property_section

        for label in self.TEXT_FIELDS:
            self.clear_field(scope, label)

        self.clear_segmented(scope, "State")
        self.clear_segmented(scope, "Postcode")

    def assert_property_details(self, data):
        scope = self.property_section

        mapping = {
            "description": "Description",
            "address": "Address",
            "suburb": "Suburb",
            "lot": "Lot",
            "plan": "Plan",
            "title_reference": "Title reference",
        }

        for key, label in mapping.items():
            if key in data:
                expect(
                    self.field(scope, label)
                ).to_have_value(str(data[key]))

        if "state" in data:
            assert self.segmented_value(
                scope, "State"
            ) == data["state"]

        if "postcode" in data:
            assert self.segmented_value(
                scope, "Postcode"
            ) == data["postcode"]