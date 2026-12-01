import re

from playwright.sync_api import expect

from pages.forms.formsSignaturePage import FormsSignaturePage


class FormsReappointmentPage(FormsSignaturePage):

    @property
    def reappointment_section(self):
        return self.part(10)

    @property
    def reappointment_client_boxes(self):
        return self.reappointment_section.locator(
            ".header-box"
        ).filter(
            has=self.page.locator(
                ".header-box-label",
                has_text=re.compile(
                    r"^\s*Client\s+\d+\s*$"
                ),
            )
        )

    def reappointment_client(self, number=1):
        return self.box(
            self.reappointment_section,
            f"Client {number}",
        )

    def fill_reappointed_agent(self, name):
        self.fill_field(
            self.reappointment_section,
            "Agent being reappointed",
            name,
        )

    def set_reappointed_until(self, value):
        self.set_date(
            self.reappointment_section,
            "Reappointed until",
            value,
        )

    def fill_reappointment_client_name(
        self, name, number=1
    ):
        self.fill_field(
            self.reappointment_client(number),
            "Full name",
            name,
        )

    def set_reappointment_signature_date(
        self, value, number=1
    ):
        self.set_date(
            self.reappointment_client(number),
            "Date",
            value,
        )

    def open_reappointment_signature(self, number=1):
        self.open_signature_modal(
            self.reappointment_client(number)
        )

    def add_reappointment_test_signature(
        self, number=1
    ):
        self.open_reappointment_signature(number)
        self.draw_test_signature()
        self.save_signature()

    def assert_reappointment_client_count(self, count):
        expect(
            self.reappointment_client_boxes
        ).to_have_count(count)

    def assert_reappointment_fields(self):
        scope = self.reappointment_section

        self.assert_field_visible(
            scope,
            "Agent being reappointed",
        )

        expect(
            self.date_input(
                scope,
                "Reappointed until",
            )
        ).to_be_visible()

        client = self.reappointment_client()

        self.assert_field_visible(
            client,
            "Full name",
        )

        expect(
            self.signature_control(client)
        ).to_be_visible()

        expect(
            self.date_input(client, "Date")
        ).to_be_visible()

    def assert_reappointment_instructions(self):
        expect(
            self.reappointment_section
        ).to_contain_text(
            "Use this section only to reappoint the agent"
        )

    def fill_reappointment_details(self, data, number=1):
        if "agent_name" in data:
            self.fill_reappointed_agent(
                data["agent_name"]
            )

        if "reappointed_until" in data:
            self.set_reappointed_until(
                data["reappointed_until"]
            )

        if "client_name" in data:
            self.fill_reappointment_client_name(
                data["client_name"],
                number,
            )

        if "signature_date" in data:
            self.set_reappointment_signature_date(
                data["signature_date"],
                number,
            )