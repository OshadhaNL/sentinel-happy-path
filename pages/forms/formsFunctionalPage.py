import re
import uuid

from pathlib import Path

from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage
from pages.forms.formsClientPage import FormsClientPage
from pages.forms.formsLicenseePage import FormsLicenseePage
from pages.forms.formsPropertyPage import FormsPropertyPage
from pages.forms.formsAppointmentPage import FormsAppointmentPage
from pages.forms.formsAgencyPage import FormsAgencyPage
from pages.forms.formsCommissionPage import FormsCommissionPage
from pages.forms.formsFeesPage import FormsFeesPage
from pages.forms.formsSignaturePage import FormsSignaturePage
from pages.forms.formsReappointmentPage import FormsReappointmentPage


class FormsFunctionalPage(FormsCommonPage):

    def __init__(self, page):
        super().__init__(page)

        self.clients = FormsClientPage(page)
        self.licensee = FormsLicenseePage(page)
        self.property_details = FormsPropertyPage(page)
        self.appointment = FormsAppointmentPage(page)
        self.agency = FormsAgencyPage(page)
        self.commission = FormsCommissionPage(page)
        self.fees = FormsFeesPage(page)
        self.signatures = FormsSignaturePage(page)
        self.reappointment = FormsReappointmentPage(page)

        self.generated_draft_ids = set()

    @property
    def download_pdf_button(self):
        return self.button(
            self.form_container,
            "Download PDF",
        )

    @property
    def save_draft_button(self):
        return self.button(
            self.form_container,
            "Save draft",
        )

    @property
    def save_send_to_sign_button(self):
        return self.button(
            self.form_container,
            "Save & Send to Sign",
        )

    @property
    def visible_modals(self):
        return self.page.locator(
            ".modal-z:visible"
        )

    @property
    def validation_messages(self):
        return self.form_container.locator(
            ".err-meg:visible, "
            ".ant-form-item-explain-error:visible"
        )

    @staticmethod
    def unique_client_name():
        suffix = "".join(
            chr(97 + int(character, 16))
            for character in uuid.uuid4().hex[:10]
        )

        return f"QA Automation Forms {suffix}"

    @staticmethod
    def unique_property_address():
        return (
            f"QA Automation Property "
            f"{uuid.uuid4().hex[:10]}"
        )

    def assert_action_buttons(self):
        expect(
            self.download_pdf_button
        ).to_be_visible()

        expect(
            self.save_draft_button
        ).to_be_visible()

        expect(
            self.save_send_to_sign_button
        ).to_be_visible()

    def create_new_form(self, form_type="Form 6"):
        self.open_new_form()
        self.select_form_type(form_type)
        self.assert_form_loaded()

    def fill_minimum_client_details(
        self,
        name=None,
        email="qa-forms@example.invalid",
    ):
        name = name or self.unique_client_name()

        self.clients.set_existing_client(False)

        self.clients.fill_client_name(name)
        self.clients.fill_client_email(email)

        return {
            "name": name,
            "email": email,
        }

    def fill_complete_form(self, data):
        client_data = data.get("clients", [])

        for number, client in enumerate(
            client_data, start=1
        ):
            if number > 1:
                self.clients.add_client()

            self.clients.fill_client_details(
                client, number
            )

        if "licensee" in data:
            self.licensee.fill_licensee_details(
                data["licensee"]
            )

        if "property" in data:
            self.property_details.fill_property_details(
                data["property"]
            )

        if "appointment" in data:
            self.appointment.fill_appointment_details(
                data["appointment"]
            )

        if "agency" in data:
            self.agency.fill_agency_details(
                data["agency"]
            )

        if "commission" in data:
            self.commission.fill_commission_details(
                data["commission"]
            )

        for index, row in enumerate(
            data.get("fee_rows", [])
        ):
            if index > 0:
                self.fees.add_fee_row()

            self.fees.fill_fee_row(
                row["description"],
                row["amount"],
                row["when_payable"],
                index,
            )

        for index, row in enumerate(
            data.get("rebate_rows", [])
        ):
            if index > 0:
                self.fees.add_rebate_row()

            self.fees.fill_rebate_row(
                row["service"],
                row["source"],
                row["amount"],
                index,
            )

        if "reappointment" in data:
            self.reappointment.fill_reappointment_details(
                data["reappointment"]
            )

    def save_draft(self):
        expect(
            self.save_draft_button
        ).to_be_enabled()

        self.save_draft_button.click()

    def download_pdf(self, destination):
        destination = Path(destination)

        destination.mkdir(
            parents=True,
            exist_ok=True,
        )

        expect(
            self.download_pdf_button
        ).to_be_enabled()

        with self.page.expect_download(
            timeout=90000
        ) as download_info:
            self.download_pdf_button.click()

        download = download_info.value

        assert download.failure() is None, (
            "PDF download failed"
        )

        filename = Path(
            download.suggested_filename
        ).name

        assert filename.lower().endswith(".pdf")

        file_path = destination / filename

        download.save_as(str(file_path))

        self.assert_valid_pdf(file_path)

        print(f"Downloaded PDF: {file_path}")

        return file_path

    @staticmethod
    def assert_valid_pdf(file_path):
        file_path = Path(file_path)

        assert file_path.exists()
        assert file_path.stat().st_size > 0

        content = file_path.read_bytes()

        assert content.startswith(b"%PDF-"), (
            "Downloaded file is not a valid PDF"
        )

        assert b"%%EOF" in content[-2048:], (
            "PDF end marker is missing"
        )

    def assert_pdf_contains(self, file_path, expected_text):
        from pypdf import PdfReader

        reader = PdfReader(str(file_path))

        assert len(reader.pages) > 0

        extracted = " ".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        normalized = " ".join(
            extracted.split()
        ).casefold()

        expected = " ".join(
            expected_text.split()
        ).casefold()

        assert expected in normalized, (
            f"Expected PDF content missing: "
            f"{expected_text}"
        )

    def send_to_sign(
        self,
        approved_test_recipients,
    ):
        """
        Only send signature requests to explicitly
        approved QA mailbox addresses.
        """

        approved = {
            email.strip().casefold()
            for email in approved_test_recipients
        }

        assert approved, (
            "No approved QA email recipients supplied"
        )

        for number in range(
            1, self.clients.client_count() + 1
        ):
            scope = self.clients.client(number)

            switch = self.clients.existing_client_switch(
                number
            )

            assert switch.get_attribute(
                "aria-checked"
            ) == "false", (
                "Sending to existing clients is blocked"
            )

            email = self.clients.field_value(
                scope,
                "Email address",
            ).strip().casefold()

            assert email in approved, (
                "Signature request recipient is not "
                "an approved QA mailbox"
            )

        expect(
            self.save_send_to_sign_button
        ).to_be_enabled()

        self.save_send_to_sign_button.click()

    def assert_validation_message(self, message):
        expect(
            self.form_container.get_by_text(
                message,
                exact=True,
            )
        ).to_be_visible(timeout=30000)

    def assert_notification(self, message):
        expect(
            self.page.get_by_text(
                message,
                exact=True,
            ).filter(visible=True)
        ).to_be_visible(timeout=30000)

    def find_record_by_property_address(
        self,
        address,
        max_pages=100,
    ):
        self.switch_saved_forms()

        self.wait_for_table(
            require_records=True
        )

        if self.current_page_number() != 1:
            self.go_to_page(1)

        visited_pages = set()

        for _ in range(max_pages):
            current = self.current_page_number()

            assert current not in visited_pages, (
                "Pagination loop detected"
            )

            visited_pages.add(current)

            row = self.rows.filter(
                has=self.page.locator(
                    "td:nth-child(1)",
                    has_text=re.compile(
                        rf"^\s*{re.escape(address)}\s*$"
                    ),
                )
            )

            if row.count() == 1:
                return row

            assert row.count() == 0, (
                "Multiple matching form records found"
            )

            if self.next_page.get_attribute(
                "aria-disabled"
            ) == "true":
                break

            self.go_next()

        raise AssertionError(
            f"Form record not found: {address}"
        )

    def remember_generated_draft(self, row):
        record_id = self.record_id(row)

        self.generated_draft_ids.add(record_id)

        return record_id