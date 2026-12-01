import pytest
from playwright.sync_api import expect


@pytest.mark.ui
class TestFormsFunctional:

    @pytest.fixture(autouse=True)
    def setup_functional(self, functional_form):
        self.form = functional_form

    def test_positive_all_action_buttons_visible(self):
        self.form.assert_action_buttons()

    def test_positive_download_pdf_button(self):
        expect(
            self.form.download_pdf_button
        ).to_be_visible()

    def test_positive_save_draft_button(self):
        expect(
            self.form.save_draft_button
        ).to_be_visible()

    def test_positive_save_send_to_sign_button(self):
        expect(
            self.form.save_send_to_sign_button
        ).to_be_visible()

    def test_positive_fill_minimum_client_details(self):
        data = self.form.fill_minimum_client_details()

        self.form.clients.assert_client_details(data)

    def test_positive_multiple_sections_data_integrity(self):
        self.form.clients.fill_client_name(
            "QA Automation Client"
        )

        self.form.licensee.fill_trading_name(
            "QA Automation Agency"
        )

        self.form.property_details.fill_address(
            "100 QA Property Street"
        )

        self.form.commission.fill_commission("2.5%")

        self.form.clients.assert_client_details(
            {"name": "QA Automation Client"}
        )

        self.form.licensee.assert_licensee_value(
            "Trading name",
            "QA Automation Agency",
        )

        self.form.property_details.assert_property_details(
            {"address": "100 QA Property Street"}
        )

        expect(
            self.form.commission.commission_input
        ).to_have_value("2.5%")

    def test_positive_download_pdf(self, tmp_path):
        self.form.fill_minimum_client_details()

        file_path = self.form.download_pdf(tmp_path)

        assert file_path.exists()
        assert file_path.suffix.lower() == ".pdf"

    def test_positive_download_pdf_not_empty(self, tmp_path):
        self.form.fill_minimum_client_details()

        file_path = self.form.download_pdf(tmp_path)

        assert file_path.stat().st_size > 0

    def test_positive_download_valid_pdf(self, tmp_path):
        self.form.fill_minimum_client_details()

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_valid_pdf(file_path)

    def test_positive_pdf_contains_client_name(self, tmp_path):
        data = self.form.fill_minimum_client_details()

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_pdf_contains(
            file_path,
            data["name"],
        )

    def test_positive_pdf_contains_property_address(self, tmp_path):
        self.form.fill_minimum_client_details()

        address = self.form.unique_property_address()

        self.form.property_details.fill_address(address)

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_pdf_contains(file_path, address)

    def test_positive_pdf_contains_licensee_name(self, tmp_path):
        self.form.fill_minimum_client_details()

        name = "QA Automation Licensee"

        self.form.licensee.fill_licensee_name(name)

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_pdf_contains(file_path, name)

    def test_positive_pdf_contains_commission(self, tmp_path):
        self.form.fill_minimum_client_details()

        commission = "2.75%"

        self.form.commission.fill_commission(commission)

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_pdf_contains(
            file_path,
            commission,
        )

    def test_positive_pdf_contains_multiple_clients(self, tmp_path):
        self.form.fill_minimum_client_details(
            name="QA Automation First Client"
        )

        self.form.clients.add_client()

        self.form.clients.fill_client_name(
            "QA Automation Second Client",
            number=2,
        )

        self.form.clients.fill_client_email(
            "qa.second@example.invalid",
            number=2,
        )

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_pdf_contains(
            file_path,
            "QA Automation First Client",
        )

        self.form.assert_pdf_contains(
            file_path,
            "QA Automation Second Client",
        )

    def test_positive_pdf_contains_latest_values(self, tmp_path):
        self.form.fill_minimum_client_details(
            name="QA Original Client"
        )

        self.form.clients.fill_client_name(
            "QA Updated Client"
        )

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_pdf_contains(
            file_path,
            "QA Updated Client",
        )

    def test_positive_pdf_contains_fee_details(self, tmp_path):
        self.form.fill_minimum_client_details()

        self.form.fees.fill_fee_row(
            "QA Photography Service",
            "250",
            "On completion",
        )

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_pdf_contains(
            file_path,
            "QA Photography Service",
        )

    def test_positive_pdf_contains_rebate_details(self, tmp_path):
        self.form.fill_minimum_client_details()

        self.form.fees.fill_rebate_row(
            "QA Advertising Rebate",
            "QA Test Supplier",
            "100",
        )

        file_path = self.form.download_pdf(tmp_path)

        self.form.assert_pdf_contains(
            file_path,
            "QA Advertising Rebate",
        )

    def test_negative_download_pdf_closes_form(self, tmp_path):
        self.form.fill_minimum_client_details()

        self.form.download_pdf(tmp_path)

        self.form.assert_form_loaded()

    def test_negative_download_pdf_clears_form_data(self, tmp_path):
        data = self.form.fill_minimum_client_details()

        self.form.download_pdf(tmp_path)

        self.form.clients.assert_client_details(data)

    def test_negative_new_form_contains_previous_client(self):
        self.form.clients.fill_client_name(
            "QA Previous Client"
        )

        self.form.return_to_listing()
        self.form.open_new_form()

        expect(
            self.form.clients.field(
                self.form.clients.client(),
                "Client Name",
            )
        ).to_have_value("")

    def test_negative_new_form_contains_previous_property(self):
        self.form.property_details.fill_address(
            "QA Previous Property"
        )

        self.form.return_to_listing()
        self.form.open_new_form()

        expect(
            self.form.property_details.field(
                self.form.property_details.property_section,
                "Address",
            )
        ).to_have_value("")

    def test_negative_client_data_overwritten_by_licensee(self):
        data = self.form.fill_minimum_client_details()

        self.form.licensee.fill_licensee_name(
            "QA Different Agent"
        )

        self.form.clients.assert_client_details(data)

    def test_negative_html_input_executes(self):
        payload = "<b>QA Test Client</b>"

        self.form.clients.fill_client_name(payload)

        expect(
            self.form.clients.field(
                self.form.clients.client(),
                "Client Name",
            )
        ).to_have_value(payload)

    def test_negative_script_input_executes(self):
        page = self.form.page

        page.evaluate(
            "() => { window.qaFormsScriptExecuted = false; }"
        )

        payload = (
            "<script>"
            "window.qaFormsScriptExecuted = true;"
            "</script>"
        )

        self.form.clients.fill_client_name(payload)

        assert page.evaluate(
            "() => window.qaFormsScriptExecuted"
        ) is False

    def test_negative_unapproved_signature_recipient(self):
        self.form.fill_minimum_client_details(
            email="unapproved@example.invalid"
        )

        with pytest.raises(
            AssertionError,
            match="not an approved QA mailbox",
        ):
            self.form.send_to_sign(
                approved_test_recipients={
                    "approved@example.invalid"
                }
            )

    def test_negative_missing_approved_signature_recipients(self):
        self.form.fill_minimum_client_details()

        with pytest.raises(
            AssertionError,
            match="No approved QA email recipients",
        ):
            self.form.send_to_sign(
                approved_test_recipients=set()
            )

    @pytest.mark.skip(
        reason="Draft cleanup and save outcome require verification"
    )
    def test_positive_save_draft_and_reopen(self):
        data = self.form.fill_minimum_client_details()

        address = self.form.unique_property_address()

        self.form.property_details.fill_address(address)

        self.form.save_draft()

        self.form.assert_loaded()

        row = self.form.find_record_by_property_address(
            address
        )

        self.form.remember_generated_draft(row)
        self.form.open_record(row)

        self.form.clients.assert_client_details(data)

        self.form.property_details.assert_property_details(
            {"address": address}
        )