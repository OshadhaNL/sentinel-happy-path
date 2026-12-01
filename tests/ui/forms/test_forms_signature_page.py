from datetime import date

import pytest
from playwright.sync_api import expect

from pages.forms.formsSignaturePage import FormsSignaturePage
from pages.forms.formsClientPage import FormsClientPage


@pytest.mark.ui
class TestFormsSignature:

    @pytest.fixture(autouse=True)
    def setup_signatures(self, new_form):
        self.form = FormsSignaturePage(new_form.page)

    def test_positive_signature_section_visible(self):
        expect(self.form.signatures_section).to_be_visible()

    def test_positive_signature_warning(self):
        self.form.assert_signature_warning()

    def test_positive_client_signature_section(self):
        expect(
            self.form.client_signature_box()
        ).to_be_visible()

    def test_positive_agent_signature_section(self):
        expect(
            self.form.agent_signature_box()
        ).to_be_visible()

    def test_positive_agent_signature_fields(self):
        self.form.assert_agent_signature_fields()

    def test_positive_client_full_name_visible(self):
        expect(
            self.form.field(
                self.form.client_signature_box(),
                "Full name",
            )
        ).to_be_visible()

    def test_positive_agent_full_name(self):
        self.form.fill_agent_full_name(
            "QA Automation Agent"
        )

    def test_positive_agent_signature_date(self):
        today = date.today().strftime("%d-%m-%Y")

        self.form.set_agent_signature_date(today)

    def test_positive_client_signature_date_visible(self):
        expect(
            self.form.date_input(
                self.form.client_signature_box(),
                "Date",
            )
        ).to_be_visible()

    def test_positive_agent_signature_control(self):
        expect(
            self.form.signature_control(
                self.form.agent_signature_box()
            )
        ).to_be_visible()

    def test_positive_open_signature_modal(self):
        self.form.open_agent_signature()

        expect(
            self.form.signature_modal
        ).to_be_visible()

    def test_positive_signature_canvas_visible(self):
        self.form.open_agent_signature()

        expect(
            self.form.signature_canvas
        ).to_be_visible()

    def test_positive_draw_signature(self):
        self.form.open_agent_signature()
        self.form.draw_test_signature()

    def test_positive_save_signature_button(self):
        self.form.open_agent_signature()

        expect(
            self.form.save_signature_button
        ).to_be_visible()

    def test_positive_save_drawn_signature(self):
        self.form.open_agent_signature()
        self.form.draw_test_signature()
        self.form.save_signature()

        expect(
            self.form.signature_modal
        ).to_be_hidden()

        expect(
            self.form.signature_control(
                self.form.agent_signature_box()
            )
        ).to_be_hidden()

    def test_positive_close_signature_modal(self):
        self.form.open_agent_signature()
        self.form.close_signature_modal()

    @pytest.mark.parametrize(
        "details",
        [
            "QA Test Attachment",
            "Schedule A\nSchedule B",
        ],
    )
    def test_positive_schedules_and_attachments(self, details):
        self.form.fill_schedules_and_attachments(details)

    def test_positive_multiple_client_signatures(self):
        clients = FormsClientPage(self.form.page)

        clients.add_clients(2)

        self.form.assert_client_signature_count(3)

    def test_negative_cancel_unsaved_signature(self):
        self.form.open_agent_signature()
        self.form.draw_test_signature()
        self.form.close_signature_modal()

        expect(
            self.form.signature_control(
                self.form.agent_signature_box()
            )
        ).to_be_visible()

    def test_negative_invalid_agent_signature_date(self):
        control = self.form.date_input(
            self.form.agent_signature_box(),
            "Date",
        )

        control.fill("31-02-2027")
        control.press("Tab")

        expect(control).not_to_have_value("31-02-2027")