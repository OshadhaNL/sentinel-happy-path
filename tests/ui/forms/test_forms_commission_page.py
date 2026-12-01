import pytest
from playwright.sync_api import expect

from pages.forms.formsCommissionPage import FormsCommissionPage


@pytest.mark.ui
class TestFormsCommission:

    @pytest.fixture(autouse=True)
    def setup_commission(self, new_form):
        self.form = FormsCommissionPage(new_form.page)

    def test_positive_commission_section_visible(self):
        expect(self.form.commission_section).to_be_visible()

    def test_positive_commission_fields_visible(self):
        self.form.assert_commission_fields()

    @pytest.mark.parametrize(
        "commission",
        [
            "2.5%",
            "3%",
            "$5000",
            "2.5% including GST",
            "$5000 payable on settlement",
        ],
    )
    def test_positive_commission_values(self, commission):
        self.form.fill_commission(commission)

    def test_positive_default_payment_option(self):
        expect(
            self.form.commission_section.locator(
                'input[type="radio"][value="settlement"]'
            )
        ).to_be_checked()

    def test_positive_select_settlement_payment(self):
        radio = self.form.commission_section.locator(
            'input[type="radio"][value="settlement"]'
        )

        radio.check()
        expect(radio).to_be_checked()

    def test_positive_select_other_payment(self):
        radio = self.form.commission_section.locator(
            'input[type="radio"][value="other"]'
        )

        radio.check()
        expect(radio).to_be_checked()

    def test_negative_multiple_payment_options_selected(self):
        scope = self.form.commission_section

        settlement = scope.locator(
            'input[type="radio"][value="settlement"]'
        )

        other = scope.locator(
            'input[type="radio"][value="other"]'
        )

        settlement.check()
        other.check()

        expect(other).to_be_checked()
        expect(settlement).not_to_be_checked()

    @pytest.mark.parametrize(
        "details",
        [
            "Payment within seven days",
            "Payment on completion\nSubject to agreement",
        ],
    )
    def test_positive_other_appointment_details(self, details):
        self.form.fill_other_appointment_details(details)

    def test_positive_edit_commission(self):
        self.form.fill_commission("2.5%")
        self.form.fill_commission("3%")

        expect(
            self.form.commission_input
        ).to_have_value("3%")

    def test_positive_clear_commission(self):
        self.form.fill_commission("2.5%")
        self.form.clear_commission()

    def test_negative_other_details_overwrite_commission(self):
        self.form.fill_commission("2.5%")

        self.form.fill_other_appointment_details(
            "Payment within seven days"
        )

        expect(
            self.form.commission_input
        ).to_have_value("2.5%")