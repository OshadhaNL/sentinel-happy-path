from datetime import date, timedelta

import pytest
from playwright.sync_api import expect

from pages.forms.formsFeesPage import FormsFeesPage


@pytest.mark.ui
class TestFormsFees:

    @pytest.fixture(autouse=True)
    def setup_fees(self, new_form):
        self.form = FormsFeesPage(new_form.page)

    def test_positive_fee_sections_visible(self):
        self.form.assert_fee_sections()

    @pytest.mark.parametrize(
        "activities",
        [
            "Online advertising",
            "Online advertising\nProperty photography",
        ],
    )
    def test_positive_marketing_activities(self, activities):
        self.form.fill_marketing_activities(activities)

    @pytest.mark.parametrize(
        "amount",
        ["100", "500", "1250.50"],
    )
    def test_positive_authorised_amount(self, amount):
        self.form.fill_authorised_amount(amount)

    def test_positive_marketing_payment_date(self):
        payment_date = (
            date.today() + timedelta(days=30)
        ).strftime("%d-%m-%Y")

        self.form.set_marketing_payment_date(payment_date)

    def test_positive_residential_repair_amount(self):
        if self.form.selected_form_type() != "Form 6":
            pytest.skip("Residential Form 6 only")

        self.form.fill_residential_repairs("500")

    def test_positive_routine_repair_amount(self):
        if self.form.selected_form_type() != "Form 6":
            pytest.skip("Residential Form 6 only")

        self.form.fill_routine_repairs("750")

    def test_positive_commercial_repair_amount(self):
        if self.form.selected_form_type() != "Form 6A":
            pytest.skip("Commercial Form 6A only")

        self.form.fill_commercial_repairs(
            "Maximum value payable by the agent "
            "without prior client approval",
            "1500",
        )

    def test_positive_add_fee_row_button(self):
        expect(self.form.add_fee_row_button).to_be_visible()
        expect(self.form.add_fee_row_button).to_be_enabled()

    def test_positive_add_rebate_row_button(self):
        expect(self.form.add_rebate_row_button).to_be_visible()
        expect(self.form.add_rebate_row_button).to_be_enabled()

    def test_positive_fill_fee_row(self):
        self.form.fill_fee_row(
            "Property photography",
            "250",
            "On completion",
        )

        self.form.assert_fee_row_values(
            "Property photography",
            "250",
            "On completion",
        )

    def test_positive_add_second_fee_row(self):
        before = self.form.fee_row_count()

        self.form.add_fee_row()

        assert self.form.fee_row_count() == before + 1

    def test_positive_add_multiple_fee_rows(self):
        before = self.form.fee_row_count()

        self.form.add_fee_row()
        self.form.add_fee_row()

        assert self.form.fee_row_count() == before + 2

    def test_positive_new_fee_row_empty(self):
        index = self.form.add_fee_row()

        self.form.assert_fee_row_empty(index)

    def test_positive_multiple_fee_row_values(self):
        self.form.fill_fee_row(
            "Photography",
            "250",
            "On completion",
            index=0,
        )

        index = self.form.add_fee_row()

        self.form.fill_fee_row(
            "Advertising",
            "500",
            "On appointment",
            index=index,
        )

        self.form.assert_fee_row_values(
            "Photography",
            "250",
            "On completion",
            index=0,
        )

        self.form.assert_fee_row_values(
            "Advertising",
            "500",
            "On appointment",
            index=index,
        )

    def test_positive_fill_rebate_row(self):
        self.form.fill_rebate_row(
            "Photography",
            "QA Test Supplier",
            "100",
        )

        self.form.assert_rebate_row_values(
            "Photography",
            "QA Test Supplier",
            "100",
        )

    def test_positive_add_second_rebate_row(self):
        before = self.form.rebate_row_count()

        self.form.add_rebate_row()

        assert self.form.rebate_row_count() == before + 1

    def test_positive_add_multiple_rebate_rows(self):
        before = self.form.rebate_row_count()

        self.form.add_rebate_row()
        self.form.add_rebate_row()

        assert self.form.rebate_row_count() == before + 2

    def test_positive_new_rebate_row_empty(self):
        index = self.form.add_rebate_row()

        self.form.assert_rebate_row_empty(index)

    def test_positive_multiple_rebate_row_values(self):
        self.form.fill_rebate_row(
            "Photography",
            "Supplier One",
            "100",
            index=0,
        )

        index = self.form.add_rebate_row()

        self.form.fill_rebate_row(
            "Advertising",
            "Supplier Two",
            "200",
            index=index,
        )

        self.form.assert_rebate_row_values(
            "Photography",
            "Supplier One",
            "100",
            index=0,
        )

        self.form.assert_rebate_row_values(
            "Advertising",
            "Supplier Two",
            "200",
            index=index,
        )

    def test_negative_fee_rows_affect_rebate_rows(self):
        before = self.form.rebate_row_count()

        self.form.add_fee_row()

        assert self.form.rebate_row_count() == before

    def test_negative_rebate_rows_affect_fee_rows(self):
        before = self.form.fee_row_count()

        self.form.add_rebate_row()

        assert self.form.fee_row_count() == before

    def test_negative_new_fee_row_overwrites_existing_row(self):
        self.form.fill_fee_row(
            "Photography",
            "250",
            "On completion",
        )

        self.form.add_fee_row()

        self.form.assert_fee_row_values(
            "Photography",
            "250",
            "On completion",
        )

    def test_negative_new_rebate_row_overwrites_existing_row(self):
        self.form.fill_rebate_row(
            "Photography",
            "QA Supplier",
            "100",
        )

        self.form.add_rebate_row()

        self.form.assert_rebate_row_values(
            "Photography",
            "QA Supplier",
            "100",
        )

    @pytest.mark.parametrize(
        "section,label",
        [
            ("marketing_section", "Authorised amount"),
            ("other_fees_section", "Amount"),
            ("rebate_section", "Estimated amount"),
        ],
    )
    def test_negative_negative_amount(self, section, label):
        scope = getattr(self.form, section)

        control = self.form.field(scope, label)

        control.fill("-100")
        control.press("Tab")

        value = control.input_value()

        assert (
            not value
            or float(value) >= 0
            or not control.evaluate(
                "element => element.validity.valid"
            )
        ), f"{label} accepts negative amounts"

    @pytest.mark.parametrize(
        "section,label",
        [
            ("marketing_section", "Authorised amount"),
            ("other_fees_section", "Amount"),
            ("rebate_section", "Estimated amount"),
        ],
    )
    def test_negative_alphabetic_amount(self, section, label):
        scope = getattr(self.form, section)

        control = self.form.field(scope, label)

        control.press_sequentially("ABC")

        assert not any(
            c.isalpha() for c in control.input_value()
        )

    def test_negative_invalid_marketing_payment_date(self):
        control = self.form.date_input(
            self.form.marketing_section,
            "When payable",
        )

        control.fill("31-02-2027")
        control.press("Tab")

        expect(control).not_to_have_value("31-02-2027")