from datetime import date, timedelta

import pytest
from playwright.sync_api import expect

from pages.forms.formsLicenseePage import FormsLicenseePage


@pytest.mark.ui
class TestFormsLicensee:

    @pytest.fixture(autouse=True)
    def setup_licensee(self, new_form):
        self.form = FormsLicenseePage(new_form.page)

    def test_positive_licensee_section_visible(self):
        expect(self.form.licensee_section).to_be_visible()

    def test_positive_all_licensee_fields(self):
        self.form.assert_licensee_fields()

    @pytest.mark.parametrize(
        "licensee_type",
        [
            "Real estate agent",
            "Property auctioneer",
        ],
    )
    def test_positive_licensee_type_selection(
        self, licensee_type
    ):
        self.form.set_licensee_type(licensee_type)

    def test_positive_resident_letting_agent(self):
        if self.form.selected_form_type() != "Form 6":
            pytest.skip("Applicable only to Form 6")

        self.form.set_licensee_type("Resident letting agent")

    def test_positive_multiple_licensee_types(self):
        self.form.set_licensee_type("Real estate agent")
        self.form.set_licensee_type("Property auctioneer")

        expect(
            self.form.licensee_type("Real estate agent")
        ).to_be_checked()

        expect(
            self.form.licensee_type("Property auctioneer")
        ).to_be_checked()

    def test_positive_deselect_licensee_type(self):
        self.form.set_licensee_type("Real estate agent")
        self.form.set_licensee_type("Real estate agent", False)

    @pytest.mark.parametrize(
        "label,value",
        [
            ("Trading name", "QA Automation Real Estate"),
            ("Licensee name", "QA Test Agent"),
            ("Address", "50 QA Test Avenue"),
            ("Suburb", "Brisbane"),
            ("Phone", "0730001234"),
            ("Fax", "0730005678"),
            ("Mobile", "0400123456"),
            ("Email address", "qa.agent@example.invalid"),
        ],
    )
    def test_positive_licensee_text_fields(self, label, value):
        self.form.fill_field(
            self.form.licensee_section,
            label,
            value,
        )

    @pytest.mark.parametrize(
        "label,count",
        [
            ("ABN", 11),
            ("ACN", 9),
            ("Licence number", 7),
            ("State", 3),
            ("Postcode", 4),
        ],
    )
    def test_positive_segmented_field_count(self, label, count):
        self.form.assert_segmented_count(
            self.form.licensee_section,
            label,
            count,
        )

    @pytest.mark.parametrize(
        "label,value",
        [
            ("ABN", "51824753556"),
            ("ACN", "004085616"),
            ("Licence number", "1234567"),
            ("State", "QLD"),
            ("Postcode", "4000"),
        ],
    )
    def test_positive_segmented_field_values(self, label, value):
        self.form.fill_segmented(
            self.form.licensee_section,
            label,
            value,
        )

    def test_positive_licence_expiry_date(self):
        future_date = (
            date.today() + timedelta(days=365)
        ).strftime("%d-%m-%Y")

        self.form.set_licence_expiry(future_date)

    def test_positive_clear_licence_expiry(self):
        future_date = (
            date.today() + timedelta(days=365)
        ).strftime("%d-%m-%Y")

        self.form.set_licence_expiry(future_date)
        self.form.clear_licence_expiry()

    def test_positive_complete_licensee_details(self):
        data = {
            "licensee_types": ["Real estate agent"],
            "trading_name": "QA Automation Real Estate",
            "licensee_name": "QA Test Agent",
            "abn": "51824753556",
            "acn": "004085616",
            "licence_number": "1234567",
            "licence_expiry": (
                date.today() + timedelta(days=365)
            ).strftime("%d-%m-%Y"),
            "address": "50 QA Test Avenue",
            "suburb": "Brisbane",
            "state": "QLD",
            "postcode": "4000",
            "phone": "0730001234",
            "mobile": "0400123456",
            "email": "qa.agent@example.invalid",
        }

        self.form.fill_licensee_details(data)

    @pytest.mark.parametrize(
        "label",
        ["ABN", "ACN", "Postcode"],
    )
    def test_negative_alphabetic_numeric_fields(self, label):
        inputs = self.form.segmented_inputs(
            self.form.licensee_section,
            label,
        )

        inputs.first.fill("A")

        value = self.form.segmented_value(
            self.form.licensee_section,
            label,
        )

        assert not any(c.isalpha() for c in value)

    @pytest.mark.parametrize(
        "label,maximum",
        [
            ("ABN", 11),
            ("ACN", 9),
            ("Licence number", 7),
            ("Postcode", 4),
        ],
    )
    def test_negative_segmented_field_overflow(
        self, label, maximum
    ):
        inputs = self.form.segmented_inputs(
            self.form.licensee_section,
            label,
        )

        inputs.first.press_sequentially(
            "12345678901234567890"
        )

        value = self.form.segmented_value(
            self.form.licensee_section,
            label,
        )

        assert len(value) <= maximum

    @pytest.mark.parametrize(
        "invalid_date",
        ["31-02-2027", "32-01-2027", "01-13-2027"],
    )
    def test_negative_invalid_licence_expiry(
        self, invalid_date
    ):
        control = self.form.date_input(
            self.form.licensee_section,
            "Licence expiry",
        )

        control.fill(invalid_date)
        control.press("Tab")

        expect(control).not_to_have_value(invalid_date)