from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class FormsFeesPage(FormsCommonPage):

    RESIDENTIAL_REPAIR_LABEL = (
        "Residential sales — repairs and maintenance limit"
    )

    ROUTINE_REPAIR_LABEL = (
        "Property management — routine repairs limit"
    )

    @property
    def fees_section(self):
        return self.part(8)

    @property
    def marketing_section(self):
        return self.section_box(8, 1)

    @property
    def repairs_section(self):
        return self.section_box(8, 2)

    @property
    def other_fees_section(self):
        return self.section_box(8, 3)

    @property
    def rebate_section(self):
        return self.section_box(8, 4)

    @property
    def add_fee_row_button(self):
        return self.button(
            self.other_fees_section,
            "Add row",
        )

    @property
    def add_rebate_row_button(self):
        return self.button(
            self.rebate_section,
            "Add row",
        )

    def fill_marketing_activities(self, value):
        self.fill_field(
            self.marketing_section,
            "Advertising / marketing activities",
            value,
        )

    def fill_authorised_amount(self, value):
        self.fill_field(
            self.marketing_section,
            "Authorised amount",
            value,
        )

    def set_marketing_payment_date(self, value):
        self.set_date(
            self.marketing_section,
            "When payable",
            value,
        )

    def fill_residential_repairs(self, value):
        self.fill_field(
            self.repairs_section,
            self.RESIDENTIAL_REPAIR_LABEL,
            value,
        )

    def fill_routine_repairs(self, value):
        self.fill_field(
            self.repairs_section,
            self.ROUTINE_REPAIR_LABEL,
            value,
        )

    def fill_commercial_repairs(self, label, value):
        self.fill_field(
            self.repairs_section,
            label,
            value,
        )

    def fee_row_count(self):
        return self.other_fees_section.locator(
            "label"
        ).filter(
            has_text=self.exact_text("Description")
        ).count()

    def rebate_row_count(self):
        return self.rebate_section.locator(
            "label"
        ).filter(
            has_text=self.exact_text("Service")
        ).count()

    def add_fee_row(self):
        before = self.fee_row_count()

        self.add_fee_row_button.click()

        expect(
            self.other_fees_section.locator(
                "label"
            ).filter(
                has_text=self.exact_text("Description")
            )
        ).to_have_count(before + 1)

        return before

    def add_rebate_row(self):
        before = self.rebate_row_count()

        self.add_rebate_row_button.click()

        expect(
            self.rebate_section.locator(
                "label"
            ).filter(
                has_text=self.exact_text("Service")
            )
        ).to_have_count(before + 1)

        return before

    def fill_fee_row(
        self,
        description,
        amount,
        when_payable,
        index=0,
    ):
        scope = self.other_fees_section

        self.fill_field(
            scope,
            "Description",
            description,
            index,
        )

        self.fill_field(
            scope,
            "Amount",
            amount,
            index,
        )

        self.fill_field(
            scope,
            "When payable",
            when_payable,
            index,
        )

    def fill_rebate_row(
        self,
        service,
        source,
        amount,
        index=0,
    ):
        scope = self.rebate_section

        self.fill_field(
            scope, "Service", service, index
        )

        self.fill_field(
            scope, "Source", source, index
        )

        self.fill_field(
            scope,
            "Estimated amount",
            amount,
            index,
        )

    def assert_fee_row_empty(self, index=0):
        for label in (
            "Description",
            "Amount",
            "When payable",
        ):
            expect(
                self.field(
                    self.other_fees_section,
                    label,
                    index,
                )
            ).to_have_value("")

    def assert_rebate_row_empty(self, index=0):
        for label in (
            "Service",
            "Source",
            "Estimated amount",
        ):
            expect(
                self.field(
                    self.rebate_section,
                    label,
                    index,
                )
            ).to_have_value("")

    def assert_fee_row_values(
        self,
        description,
        amount,
        when_payable,
        index=0,
    ):
        expected = {
            "Description": description,
            "Amount": amount,
            "When payable": when_payable,
        }

        for label, value in expected.items():
            expect(
                self.field(
                    self.other_fees_section,
                    label,
                    index,
                )
            ).to_have_value(str(value))

    def assert_rebate_row_values(
        self,
        service,
        source,
        amount,
        index=0,
    ):
        expected = {
            "Service": service,
            "Source": source,
            "Estimated amount": amount,
        }

        for label, value in expected.items():
            expect(
                self.field(
                    self.rebate_section,
                    label,
                    index,
                )
            ).to_have_value(str(value))

    def assert_fee_sections(self):
        for section in (
            self.marketing_section,
            self.repairs_section,
            self.other_fees_section,
            self.rebate_section,
        ):
            expect(section).to_be_visible()