from datetime import date, timedelta

import pytest
from playwright.sync_api import expect

from pages.forms.formsReappointmentPage import FormsReappointmentPage
from pages.forms.formsClientPage import FormsClientPage
from pages.forms.formsSignaturePage import FormsSignaturePage


@pytest.mark.ui
class TestFormsReappointment:

    @pytest.fixture(autouse=True)
    def setup_reappointment(self, new_form):
        self.form = FormsReappointmentPage(new_form.page)

    def test_positive_reappointment_section_visible(self):
        expect(
            self.form.reappointment_section
        ).to_be_visible()

    def test_positive_reappointment_fields_visible(self):
        self.form.assert_reappointment_fields()

    def test_positive_reappointed_agent_name(self):
        self.form.fill_reappointed_agent(
            "QA Automation Reappointed Agent"
        )

    def test_positive_reappointed_until_date(self):
        future_date = (
            date.today() + timedelta(days=60)
        ).strftime("%d-%m-%Y")

        self.form.set_reappointed_until(future_date)

    def test_positive_clear_reappointment_date(self):
        future_date = (
            date.today() + timedelta(days=60)
        ).strftime("%d-%m-%Y")

        self.form.set_reappointed_until(future_date)

        self.form.clear_date(
            self.form.reappointment_section,
            "Reappointed until",
        )

    def test_positive_reappointment_client_section(self):
        expect(
            self.form.reappointment_client()
        ).to_be_visible()

    def test_positive_reappointment_client_full_name_visible(self):
        expect(
            self.form.field(
                self.form.reappointment_client(),
                "Full name",
            )
        ).to_be_visible()

    def test_positive_reappointment_signature_control_visible(self):
        expect(
            self.form.signature_control(
                self.form.reappointment_client()
            )
        ).to_be_visible()

    def test_positive_reappointment_signature_date_visible(self):
        expect(
            self.form.date_input(
                self.form.reappointment_client(),
                "Date",
            )
        ).to_be_visible()

    def test_positive_additional_reappointment_clients(self):
        clients = FormsClientPage(self.form.page)

        clients.add_clients(2)

        self.form.assert_reappointment_client_count(3)

    def test_negative_invalid_reappointment_date(self):
        control = self.form.date_input(
            self.form.reappointment_section,
            "Reappointed until",
        )

        control.fill("31-02-2027")
        control.press("Tab")

        expect(control).not_to_have_value("31-02-2027")

    def test_negative_reappointment_overwrites_agent_name(self):
        signatures = FormsSignaturePage(self.form.page)

        signatures.fill_agent_full_name(
            "QA Original Agent"
        )

        self.form.fill_reappointed_agent(
            "QA Reappointed Agent"
        )

        expect(
            signatures.field(
                signatures.agent_signature_box(),
                "Full name",
            )
        ).to_have_value("QA Original Agent")