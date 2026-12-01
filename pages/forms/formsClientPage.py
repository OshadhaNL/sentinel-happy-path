import re

from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class FormsClientPage(FormsCommonPage):

    TEXT_FIELDS = (
        "Client Name",
        "Address",
        "Suburb",
        "Phone",
        "Fax",
        "Mobile",
        "Email address",
    )

    @property
    def client_section(self):
        return self.part(1)

    @property
    def client_boxes(self):
        return self.client_section.locator(
            ".header-box"
        ).filter(
            has=self.page.locator(
                ".header-box-label",
                has_text=re.compile(
                    r"^\s*Client\s+\d+\s*$"
                ),
            )
        )

    @property
    def add_client_button(self):
        return self.page.locator("main button").filter(
            has_text=re.compile(
                r"Add\s+Client",
                re.IGNORECASE,
            )
        ).filter(visible=True)

    def client(self, number=1):
        return self.box(
            self.client_section,
            f"Client {number}",
        )

    def client_count(self):
        return self.client_boxes.count()

    def existing_client_switch(self, number=1):
        return self.client(number).get_by_role("switch")

    def set_existing_client(self, enabled=True, number=1):
        switch = self.existing_client_switch(number)

        expected = str(enabled).lower()

        expect(switch).to_be_visible()

        if switch.get_attribute("aria-checked") != expected:
            switch.click()

        expect(switch).to_have_attribute(
            "aria-checked", expected
        )

    def client_type_select(self, number=1):
        return self.dropdown(
            self.client(number),
            "Client Type",
        )

    def client_type_options(self, number=1):
        return self.dropdown_values(
            self.client_type_select(number)
        )

    def choose_client_type(self, value, number=1):
        self.select_dropdown(
            self.client_type_select(number),
            value,
        )

    def selected_client_type(self, number=1):
        return self.selected_dropdown_value(
            self.client_type_select(number)
        )

    def fill_client_name(self, name, number=1):
        self.fill_field(
            self.client(number),
            "Client Name",
            name,
        )

    def fill_client_email(self, email, number=1):
        self.fill_field(
            self.client(number),
            "Email address",
            email,
        )

    def fill_client_address(self, address, number=1):
        self.fill_field(
            self.client(number),
            "Address",
            address,
        )

    def set_gst(self, registered=True, number=1):
        scope = self.field_container(
            self.client(number),
            "Registered for GST?",
        )

        selected = "Yes" if registered else "No"
        opposite = "No" if registered else "Yes"

        self.select_radio(scope, selected)

        expect(
            self.radio(scope, opposite)
        ).not_to_be_checked()

    def fill_state(self, state, number=1):
        self.fill_segmented(
            self.client(number),
            "State",
            state,
        )

    def fill_postcode(self, postcode, number=1):
        self.fill_segmented(
            self.client(number),
            "Postcode",
            postcode,
        )

    def fill_client_details(self, data, number=1):
        scope = self.client(number)

        if "client_type" in data:
            self.choose_client_type(
                data["client_type"], number
            )

        if "gst" in data:
            self.set_gst(data["gst"], number)

        mapping = {
            "name": "Client Name",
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

        if "state" in data:
            self.fill_state(
                data["state"], number
            )

        if "postcode" in data:
            self.fill_postcode(
                data["postcode"], number
            )

    def assert_client_fields(self, number=1):
        scope = self.client(number)

        expect(
            self.existing_client_switch(number)
        ).to_be_visible()

        expect(
            self.client_type_select(number)
        ).to_be_visible()

        for label in self.TEXT_FIELDS:
            self.assert_field_visible(scope, label)

        self.assert_segmented_count(
            scope, "State", 3
        )

        self.assert_segmented_count(
            scope, "Postcode", 4
        )

    def assert_required_client_fields(self, number=1):
        scope = self.client(number)

        for label in (
            "Client Type",
            "Client Name",
            "Email address",
        ):
            self.assert_required_indicator(
                scope, label
            )

    def add_client(self):
        before = self.client_count()

        self.add_client_button.click()

        expect(self.client_boxes).to_have_count(
            before + 1
        )

        expect(
            self.client(before + 1)
        ).to_be_visible()

        return before + 1

    def add_clients(self, amount):
        for _ in range(amount):
            self.add_client()

    def assert_client_numbering(self):
        for number in range(
            1, self.client_count() + 1
        ):
            expect(
                self.client(number)
            ).to_be_visible()

    def assert_client_empty(self, number=1):
        scope = self.client(number)

        for label in self.TEXT_FIELDS:
            expect(
                self.field(scope, label)
            ).to_have_value("")

    def assert_client_details(self, data, number=1):
        scope = self.client(number)

        mapping = {
            "name": "Client Name",
            "address": "Address",
            "suburb": "Suburb",
            "phone": "Phone",
            "fax": "Fax",
            "mobile": "Mobile",
            "email": "Email address",
        }

        for key, label in mapping.items():
            if key in data:
                expect(
                    self.field(scope, label)
                ).to_have_value(str(data[key]))

        for key, label in (
            ("state", "State"),
            ("postcode", "Postcode"),
        ):
            if key in data:
                assert self.segmented_value(
                    scope, label
                ) == str(data[key])