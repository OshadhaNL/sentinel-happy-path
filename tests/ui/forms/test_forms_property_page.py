import pytest
from playwright.sync_api import expect

from pages.forms.formsPropertyPage import FormsPropertyPage
from pages.forms.formsClientPage import FormsClientPage
from pages.forms.formsLicenseePage import FormsLicenseePage


@pytest.mark.ui
class TestFormsProperty:

    @pytest.fixture(autouse=True)
    def setup_property(self, new_form):
        self.form = FormsPropertyPage(new_form.page)

    def test_positive_property_section_visible(self):
        expect(self.form.property_section).to_be_visible()

    def test_positive_property_fields_visible(self):
        self.form.assert_property_fields()

    @pytest.mark.parametrize(
        "label,value",
        [
            ("Description", "QA Test Residential Property"),
            ("Description", "First floor\nThree bedrooms"),
            ("Address", "100 QA Property Street"),
            ("Suburb", "Brisbane"),
            ("Lot", "123"),
            ("Plan", "RP123456"),
            ("Title reference", "12345678"),
        ],
    )
    def test_positive_property_text_fields(self, label, value):
        self.form.fill_field(
            self.form.property_section,
            label,
            value,
        )

    def test_positive_property_state(self):
        self.form.fill_state("QLD")

    def test_positive_property_postcode(self):
        self.form.fill_postcode("4000")

    def test_positive_complete_property_details(self):
        data = {
            "description": "QA Automation Property",
            "address": "100 QA Property Street",
            "suburb": "Brisbane",
            "state": "QLD",
            "postcode": "4000",
            "lot": "123",
            "plan": "RP123456",
            "title_reference": "12345678",
        }

        self.form.fill_property_details(data)
        self.form.assert_property_details(data)

    def test_positive_edit_property_address(self):
        self.form.fill_address("100 Original Street")
        self.form.fill_address("200 Updated Street")

        self.form.assert_property_details(
            {"address": "200 Updated Street"}
        )

    def test_positive_clear_property_details(self):
        self.form.fill_property_details(
            {
                "description": "QA Property",
                "address": "QA Test Street",
                "suburb": "Brisbane",
                "state": "QLD",
                "postcode": "4000",
                "lot": "123",
                "plan": "RP123",
                "title_reference": "12345678",
            }
        )

        self.form.clear_property_details()

        for label in self.form.TEXT_FIELDS:
            expect(
                self.form.field(
                    self.form.property_section,
                    label,
                )
            ).to_have_value("")

    def test_negative_alphabetic_property_postcode(self):
        inputs = self.form.segmented_inputs(
            self.form.property_section,
            "Postcode",
        )

        inputs.first.fill("A")

        value = self.form.segmented_value(
            self.form.property_section,
            "Postcode",
        )

        assert not any(c.isalpha() for c in value)

    def test_negative_property_postcode_overflow(self):
        inputs = self.form.segmented_inputs(
            self.form.property_section,
            "Postcode",
        )

        inputs.first.press_sequentially("123456789")

        assert len(
            self.form.segmented_value(
                self.form.property_section,
                "Postcode",
            )
        ) <= 4

    def test_negative_property_overwrites_client_address(self):
        clients = FormsClientPage(self.form.page)

        clients.fill_client_address("10 QA Client Street")

        self.form.fill_address("20 QA Property Street")

        clients.assert_client_details(
            {"address": "10 QA Client Street"}
        )

    def test_negative_property_overwrites_licensee_address(self):
        licensee = FormsLicenseePage(self.form.page)

        licensee.fill_field(
            licensee.licensee_section,
            "Address",
            "30 QA Agent Street",
        )

        self.form.fill_address("40 QA Property Street")

        licensee.assert_licensee_value(
            "Address",
            "30 QA Agent Street",
        )