import re

from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class FormsCommissionPage(FormsCommonPage):

    COMMISSION_LABEL = (
        "Commission including GST "
        "(percentage or dollar amount)"
    )

    OTHER_APPOINTMENT_LABEL = (
        "For all other appointment types"
    )

    @property
    def commission_section(self):
        return self.part(7)

    @property
    def commission_input(self):
        return self.field(
            self.commission_section,
            self.COMMISSION_LABEL,
        )

    @property
    def sales_auctions_radio(self):
        return self.commission_section.locator(
            'input[type="radio"][value="settlement"]'
        )

    @property
    def other_radio(self):
        return self.radio(
            self.commission_section,
            "Other",
        )

    @property
    def other_appointment_input(self):
        return self.field(
            self.commission_section,
            self.OTHER_APPOINTMENT_LABEL,
        )

    def fill_commission(self, value):
        self.fill_field(
            self.commission_section,
            self.COMMISSION_LABEL,
            value,
        )

    def select_sales_auctions(self):
        self.sales_auctions_radio.check()

        expect(
            self.sales_auctions_radio
        ).to_be_checked()

        expect(
            self.other_radio
        ).not_to_be_checked()

    def select_other_payment(self):
        self.other_radio.check()

        expect(self.other_radio).to_be_checked()

        expect(
            self.sales_auctions_radio
        ).not_to_be_checked()

    def fill_other_appointment_details(self, value):
        self.fill_field(
            self.commission_section,
            self.OTHER_APPOINTMENT_LABEL,
            value,
        )

    def assert_commission_fields(self):
        expect(
            self.commission_input
        ).to_be_visible()

        expect(
            self.sales_auctions_radio
        ).to_be_visible()

        expect(self.other_radio).to_be_visible()

        expect(
            self.other_appointment_input
        ).to_be_visible()

    def clear_commission(self):
        self.commission_input.fill("")

        expect(
            self.commission_input
        ).to_have_value("")

    def fill_commission_details(self, data):
        if "commission" in data:
            self.fill_commission(
                data["commission"]
            )

        if data.get("payment_type") == "sales":
            self.select_sales_auctions()

        elif data.get("payment_type") == "other":
            self.select_other_payment()

        if "other_details" in data:
            self.fill_other_appointment_details(
                data["other_details"]
            )