from datetime import date, timedelta

import pytest
from playwright.sync_api import expect

from pages.forms.formsAppointmentPage import FormsAppointmentPage


@pytest.mark.ui
class TestFormsAppointment:

    @pytest.fixture(autouse=True)
    def setup_appointment(self, new_form):
        self.form = FormsAppointmentPage(new_form.page)

    def test_positive_appointment_sections_visible(self):
        self.form.assert_appointment_sections()

    def test_positive_termination_section_visible(self):
        self.form.assert_termination_visible()

    @pytest.mark.parametrize(
        "service",
        ["Sale", "Purchase", "Auction", "Other"],
    )
    def test_positive_select_service(self, service):
        self.form.set_service(service)

    def test_positive_select_leasing_service(self):
        if self.form.selected_form_type() != "Form 6A":
            pytest.skip("Leasing is specific to Form 6A")

        self.form.set_service("Leasing")

    def test_positive_select_letting_service(self):
        if self.form.selected_form_type() == "Form 6":
            service = "Letting / rent collection / management"
        else:
            service = "Letting / collection of rent / management"

        self.form.set_service(service)

    def test_positive_multiple_service_selection(self):
        self.form.select_services(
            ["Sale", "Purchase", "Auction"]
        )

        for service in ["Sale", "Purchase", "Auction"]:
            expect(
                self.form.checkbox(
                    self.form.performance_section,
                    service,
                )
            ).to_be_checked()

    def test_positive_deselect_service(self):
        self.form.set_service("Sale")
        self.form.set_service("Sale", False)

    def test_positive_clear_services(self):
        self.form.select_services(["Sale", "Purchase"])
        self.form.clear_services()

    def test_positive_select_single_appointment(self):
        radio = self.form.term_section.locator(
            'input[type="radio"][value="single"]'
        )

        radio.check()
        expect(radio).to_be_checked()

    def test_positive_select_continuing_appointment(self):
        radio = self.form.term_section.locator(
            'input[type="radio"][value="continuing"]'
        )

        radio.check()
        expect(radio).to_be_checked()

    def test_negative_multiple_appointment_terms_selected(self):
        single = self.form.term_section.locator(
            'input[type="radio"][value="single"]'
        )

        continuing = self.form.term_section.locator(
            'input[type="radio"][value="continuing"]'
        )

        single.check()
        continuing.check()

        expect(continuing).to_be_checked()
        expect(single).not_to_be_checked()

    def test_positive_start_date(self):
        start_date = (
            date.today() + timedelta(days=1)
        ).strftime("%d-%m-%Y")

        self.form.set_start_date(start_date)

    def test_positive_clear_start_date(self):
        start_date = (
            date.today() + timedelta(days=1)
        ).strftime("%d-%m-%Y")

        self.form.set_start_date(start_date)

        self.form.clear_date(
            self.form.term_section,
            "Start date",
        )

    def test_positive_price_type_dropdown(self):
        expect(self.form.price_type_select).to_be_visible()

    def test_positive_price_type_options(self):
        options = self.form.price_type_options()

        assert options
        assert len(options) == len(set(options))

    def test_positive_select_all_price_types(self):
        options = self.form.price_type_options()

        for option in options:
            self.form.choose_price_type(option)

            assert self.form.selected_dropdown_value(
                self.form.price_type_select
            ) == option

    @pytest.mark.parametrize(
        "price",
        ["100000", "500000", "1250000", "750000.50"],
    )
    def test_positive_property_price(self, price):
        self.form.fill_price(price)

    def test_positive_edit_property_price(self):
        self.form.fill_price("500000")
        self.form.fill_price("600000")

    def test_positive_electronic_price_range(self):
        if self.form.selected_form_type() != "Form 6":
            pytest.skip("Residential Form 6 only")

        self.form.fill_price_range("450000", "550000")

    @pytest.mark.parametrize(
        "instructions",
        [
            "QA test appointment instructions.",
            "First instruction\nSecond instruction",
        ],
    )
    def test_positive_appointment_instructions(self, instructions):
        control = self.form.instructions_section.locator(
            "textarea"
        )

        expect(control).to_have_count(1)

        control.fill(instructions)

        expect(control).to_have_value(instructions)

    def test_positive_clear_appointment_instructions(self):
        control = self.form.instructions_section.locator(
            "textarea"
        )

        control.fill("QA test instructions")
        control.fill("")

        expect(control).to_have_value("")

    @pytest.mark.parametrize(
        "text",
        ["Open listing", "Continuing appointments"],
    )
    def test_positive_termination_information(self, text):
        expect(
            self.form.termination_section
        ).to_contain_text(text)

    @pytest.mark.parametrize(
        "invalid_date",
        ["31-02-2027", "32-01-2027", "01-13-2027"],
    )
    def test_negative_invalid_start_date(self, invalid_date):
        control = self.form.date_input(
            self.form.term_section,
            "Start date",
        )

        control.fill(invalid_date)
        control.press("Tab")

        expect(control).not_to_have_value(invalid_date)

    def test_negative_alphabetic_price(self):
        control = self.form.field(
            self.form.price_section,
            "Price",
        )

        control.press_sequentially("ABC")

        assert not any(
            c.isalpha() for c in control.input_value()
        )

    def test_negative_price_value(self):
        control = self.form.field(
            self.form.price_section,
            "Price",
        )

        control.fill("-500")
        control.press("Tab")

        value = control.input_value()

        assert (
            not value
            or float(value) >= 0
            or not control.evaluate(
                "element => element.validity.valid"
            )
        ), "Negative property price accepted"