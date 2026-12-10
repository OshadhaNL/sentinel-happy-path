from config.tenant_loader import tenant_text, tenant_data

import os
import re
from datetime import date, timedelta
from decimal import Decimal
from urllib.parse import urlsplit
from io import BytesIO

import pytest
from playwright.sync_api import (
    Page,
    expect,
    TimeoutError as PlaywrightTimeoutError,
)

from pages.login.loginPage import LoginPage
from pages.transactionPage import TransactionPage


@pytest.mark.ui
class TestTransactionPage:

    @pytest.fixture(autouse=True)
    def setup_transaction(self, page: Page, base_url: str):
        self.page = page

        email = os.getenv("TEST_EMAIL")
        password = os.getenv("TEST_PASSWORD")

        assert email, "Set TEST_EMAIL"
        assert password, "Set TEST_PASSWORD"

        page.set_default_navigation_timeout(60000)

        login = LoginPage(page)

        try:
            login.open(base_url)
        except PlaywrightTimeoutError:
            if tenant_text("/nolimit/login") not in page.url:
                raise

        login.enter_email(email)
        login.enter_password(password)
        login.click_login()

        expect(page).to_have_url(
            re.compile(tenant_text(r".*/nolimit/app/home/?$")),
            timeout=60000,
        )

        self.transaction = TransactionPage(page)
        self.transaction.open()

    # ==========================================
    # Main page
    # ==========================================

    def test_transaction_heading(self):
        expect(
            self.transaction.heading
        ).to_be_visible()

    def test_transaction_description(self):
        expect(
            self.transaction.description
        ).to_be_visible()

    # ==========================================
    # Search
    # ==========================================

    def test_search_input_visible(self):
        expect(
            self.transaction.search_input
        ).to_be_visible()

    def test_search_placeholder(self):
        expect(
            self.transaction.search_input
        ).to_have_attribute(
            "placeholder",
            re.compile(r"^Search by ID, property, type, status"),
        )

    def test_search_accepts_any_characters(self):
        text = "Test123!@#"

        self.transaction.search_input.fill(text)

        expect(
            self.transaction.search_input
        ).to_have_value(text)

    def test_search_icon_visible(self):
        expect(
            self.transaction.search_icon
        ).to_be_visible()

    def test_search_button_visible(self):
        expect(
            self.transaction.search_button
        ).to_be_visible()

    def test_clear_icon_visible(self):
        self.transaction.search_input.fill("Example")

        expect(
            self.transaction.clear_icon
        ).to_be_visible()

    def test_clear_search(self):
        self.transaction.search_input.fill("Example")
        self.transaction.clear_search()

        expect(
            self.transaction.search_input
        ).to_have_value("")

    def test_search_by_transaction_id(self):
        transaction_id = (
            self.transaction.first_transaction_id()
        )

        self.transaction.search_for_record(
            transaction_id,
            column=0,
        )

        ids = [
            record["id"]
            for record in self.transaction.get_current_records()
        ]

        assert transaction_id in ids

    def test_search_by_property(self):
        records = self.transaction.get_current_records()
        assert records, "Transaction table is empty"

        address = records[0]["property"]
        assert address

        self.transaction.search_for_record(
            address,
            column=1,
        )

        found = self.transaction.get_current_records()

        assert any(
            address.casefold() in record["property"].casefold()
            for record in found
        )

    # ==========================================
    # Date filter
    # ==========================================

    def test_date_filter_visible(self):
        expect(
            self.transaction.date_range
        ).to_be_visible()

    def test_date_placeholders(self):
        expect(
            self.transaction.start_date
        ).to_have_attribute(
            "placeholder",
            "Start Date",
        )

        expect(
            self.transaction.end_date
        ).to_have_attribute(
            "placeholder",
            "End Date",
        )

    def test_date_calendar_icon(self):
        expect(
            self.transaction.date_range.locator(
                ".anticon-calendar"
            )
        ).to_be_visible()

    def test_date_filter_calendar_opens(self):
        self.transaction.start_date.click()

        expect(
            self.transaction.calendar_popup()
        ).to_be_visible()

    def test_start_and_end_date_selection(self):
        today = date.today()
        start = today.replace(day=1)

        self.transaction.select_date_range(
            start.isoformat(),
            today.isoformat(),
        )

        expect(
            self.transaction.start_date
        ).not_to_have_value("")

        expect(
            self.transaction.end_date
        ).not_to_have_value("")

    # ==========================================
    # Main buttons
    # ==========================================

    def test_add_transaction_button(self):
        expect(
            self.transaction.add_button
        ).to_be_visible()

    def test_add_transaction_plus_icon(self):
        expect(
            self.transaction.add_button.locator(
                "i.fa-plus"
            )
        ).to_be_visible()

    def test_export_button(self):
        expect(
            self.transaction.export_button
        ).to_be_visible()

    # ==========================================
    # Transaction table
    # ==========================================

    def test_table_visible(self):
        expect(
            self.transaction.table
        ).to_be_visible()

    @pytest.mark.parametrize(
        "position,header",
        list(enumerate(TransactionPage.HEADERS)),
    )
    def test_column_headers(self, position, header):
        expect(
            self.transaction.headers.nth(position)
        ).to_have_text(header)

    def test_transaction_id_value(self):
        record = self.transaction.get_current_records()[0]

        assert re.fullmatch(
            r"TR-\d+",
            record["id"],
        )

    def test_property_address_value(self):
        record = self.transaction.get_current_records()[0]

        assert record["property"], (
            "Property Address is empty"
        )

    def test_property_type_value(self):
        records = self.transaction.get_current_records()

        assert records[0]["property_type"] in (
            "Commercial",
            "Residential",
        )

    def test_buyer_name_column_value(self):
        self.transaction.require_records()

        expect(
            self.transaction.rows.first.locator("td").nth(2)
        ).to_be_visible()

    def test_vendor_seller_column_value(self):
        self.transaction.require_records()

        expect(
            self.transaction.rows.first.locator("td").nth(3)
        ).to_be_visible()

    def test_payment_column_value(self):
        record = self.transaction.get_current_records()[0]

        assert record["payment"] in (
            "Bank Transfer",
            "Cash",
        )

    def test_contract_sale_value_column(self):
        expect(
            self.transaction.rows.first.locator(
                "td"
            ).nth(5)
        ).to_be_visible()

    def test_date_column_value(self):
        record = self.transaction.get_current_records()[0]

        assert re.fullmatch(
            r"\d{2}-\d{2}-\d{4}",
            record["date"],
        )

    # ==========================================
    # Date sorting
    # ==========================================

    def test_date_sort_icons(self):
        expect(
            self.transaction.date_header.locator(
                ".ant-table-column-sorter-up"
            )
        ).to_be_visible()

        expect(
            self.transaction.date_header.locator(
                ".ant-table-column-sorter-down"
            )
        ).to_be_visible()

    def test_first_click_sorts_ascending(self):
        self.transaction.reset_date_sort()

        actual = self.transaction.click_date_sort()

        assert actual == "ascending"

    def test_second_click_sorts_descending(self):
        self.transaction.reset_date_sort()

        assert (
            self.transaction.click_date_sort()
            == "ascending"
        )

        assert (
            self.transaction.click_date_sort()
            == "descending"
        )

    def test_third_click_clears_sorting(self):
        self.transaction.reset_date_sort()

        self.transaction.click_date_sort()
        self.transaction.click_date_sort()

        assert (
            self.transaction.click_date_sort()
            == "none"
        )

    @pytest.mark.xfail(
        reason="Known application bug: Date sorting is not global across pagination",
        strict=True,
    )
    def test_dates_sorted_ascending(self):
        self.transaction.verify_sorted_dates("ascending")

    @pytest.mark.xfail(
        reason="Known application bug: Date sorting is not global across pagination",
        strict=True,
    )
    def test_dates_sorted_descending(self):
        self.transaction.verify_sorted_dates("descending")

    def test_date_sort_ascending_per_page(self):
        self.transaction.verify_date_sort_per_page(
            "ascending"
        )

    def test_date_sort_descending_per_page(self):
        self.transaction.verify_date_sort_per_page(
            "descending"
        )

    # ==========================================
    # Pagination
    # ==========================================

    def test_pagination_visible(self):
        expect(
            self.transaction.pagination
        ).to_be_visible()

    def test_pagination_next_button(self):
        expect(
            self.transaction.pagination.locator(
                ".ant-pagination-next"
            )
        ).to_be_visible()

    # ==========================================
    # Table edit buttons
    # ==========================================

    def test_edit_button_visible(self):
        self.transaction.require_records()

        expect(
            self.transaction.rows.first.locator(
                'button[title="Edit"]'
            )
        ).to_be_visible()

    def test_edit_icon_visible(self):
        self.transaction.require_records()

        expect(
            self.transaction.rows.first.locator(
                'button[title="Edit"] i.fa-pen'
            )
        ).to_be_visible()

    # ==========================================
    # Edit Transaction modal
    # ==========================================

    def test_edit_transaction_opens(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.edit_modal
        ).to_be_visible()

    def test_edit_transaction_title(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.edit_modal.locator(
                ".modal-z-title h6"
            ).first
        ).to_have_text("Edit Transaction")

    def test_edit_close_icon(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.edit_modal.locator(
                ":scope > .modal-z-bg > .modal-z-card > "
                "button.modal-z-close i.fa-times-circle"
            ).first
        ).to_be_visible()

    def test_edit_close_button(self):
        self.transaction.open_edit_first()
        self.transaction.close_modal()

        expect(
            self.transaction.edit_modal
        ).to_be_hidden()

    def test_edit_cancel_button(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.edit_modal.locator(
                "button.modal-z-secondary-btn"
            )
        ).to_have_text("Cancel")

    def test_edit_cancel_closes_popup(self):
        self.transaction.open_edit_first()
        self.transaction.cancel_modal()

        expect(
            self.transaction.edit_modal
        ).to_be_hidden()

    def test_edit_save_changes_button(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.edit_modal.locator(
                "button.modal-z-primary-btn"
            )
        ).to_have_text("Save Changes")

    def test_edit_transaction_details_heading(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.edit_modal.get_by_text(
                "Transaction Details",
                exact=True,
            )
        ).to_be_visible()

    def test_edit_connected_party_heading(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.edit_modal.get_by_text(
                "Connected Party Details",
                exact=True,
            )
        ).to_be_visible()

    # ==========================================
    # Edit form labels and required fields
    # ==========================================

    @pytest.mark.parametrize(
        "field_id,label",
        list(TransactionPage.FORM_FIELDS.items()),
    )
    def test_edit_field_labels(self, field_id, label):
        self.transaction.open_edit_first()

        expect(
            self.transaction.field_label(field_id)
        ).to_contain_text(label)

    @pytest.mark.parametrize(
        "field_id",
        TransactionPage.REQUIRED_FIELDS,
    )
    def test_edit_required_fields(self, field_id):
        self.transaction.open_edit_first()
        self.transaction.verify_required(field_id)

    # ==========================================
    # Edit existing values
    # ==========================================

    def test_edit_previous_property_address(self):
        v = self.transaction
        address = v.get_current_records()[0]["property"]
        v.open_edit_first()
        v.page.wait_for_function("""expected => {
            const modal = document.querySelector('.modal-z.modal-z-open.style-modal:not(.document-preview-modal)');
            const field = modal?.querySelector('.input-box:has(label[for="property"])');
            const item = field?.querySelector('.ant-select-selection-item');
            return [item?.getAttribute('title'), item?.innerText, field?.querySelector('input')?.value].some(v => v?.trim() === expected);
        }""", arg=address, timeout=15000)
        assert v.selected_option("property") == address

    def test_edit_property_address_editable(self):
        self.transaction.open_edit_first()

        self.transaction.fill_field(
            "property",
            "Temporary Edit Address",
        )

        self.transaction.cancel_modal()

    def test_edit_property_type_previous_value(self):
        self.transaction.open_edit_first()

        assert self.transaction.selected_option(
            "propertyType"
        ) in TransactionPage.PROPERTY_TYPES

    def test_edit_payment_method_previous_value(self):
        self.transaction.open_edit_first()

        assert self.transaction.selected_option(
            "paymentMethod"
        ) in TransactionPage.PAYMENT_METHODS

    def test_edit_currency_previous_value(self):
        self.transaction.open_edit_first()

        selected = self.transaction.selected_option(
            "currency"
        )

        assert selected[:3] in TransactionPage.CURRENCY_CODES

    @pytest.mark.parametrize(
        "field_id",
        ["propertyValue", "amount"],
    )
    def test_edit_amount_fields_editable(self, field_id):
        self.transaction.open_edit_first()

        self.transaction.fill_field(
            field_id,
            "5000",
        )

        self.transaction.cancel_modal()

    def test_edit_date_previous_value(self):
        self.transaction.open_edit_first()

        value = self.transaction.active_modal.locator(
            'input[placeholder="Select date and time"]'
        ).input_value()

        assert re.fullmatch(
            r"\d{2}-\d{2}-\d{4}",
            value,
        )

    def test_edit_calendar_icon(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.active_modal.locator(
                ".custom-datepicker .anticon-calendar"
            )
        ).to_be_visible()

    def test_edit_date_selectable(self):
        self.transaction.open_edit_first()

        self.transaction.select_form_date(
            date.today().isoformat()
        )

        self.transaction.cancel_modal()

    # ==========================================
    # Edit form dropdowns
    # ==========================================

    @pytest.mark.parametrize(
        "property_type",
        TransactionPage.PROPERTY_TYPES,
    )
    def test_edit_property_type_selectable(
        self, property_type
    ):
        self.transaction.open_edit_first()

        self.transaction.select_option(
            "propertyType",
            property_type,
        )

        self.transaction.cancel_modal()

    @pytest.mark.parametrize(
        "payment",
        TransactionPage.PAYMENT_METHODS,
    )
    def test_edit_payment_method_selectable(self, payment):
        self.transaction.open_edit_first()

        self.transaction.select_option(
            "paymentMethod",
            payment,
        )

        self.transaction.cancel_modal()

    @pytest.mark.parametrize(
        "currency",
        TransactionPage.CURRENCY_CODES,
    )
    def test_edit_currency_selectable(self, currency):
        self.transaction.open_edit_first()

        self.transaction.select_currency(currency)

        self.transaction.cancel_modal()

    # ==========================================
    # Edit connected parties
    # ==========================================

    def test_edit_vendor_dropdown_visible(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.party_dropdown("seller")
        ).to_be_visible()

    def test_edit_buyer_dropdown_visible(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.party_dropdown("buyer")
        ).to_be_visible()

    def test_edit_vendor_dropdown_enabled(self):
        self.transaction.open_edit_first()

        dropdown = self.transaction.party_dropdown("seller")

        expect(dropdown).to_be_visible()
        expect(dropdown).not_to_have_class(
            re.compile(r"\bant-select-disabled\b")
        )

        combobox = dropdown.get_by_role("combobox")
        expect(combobox).to_be_enabled()

    def test_edit_buyer_dropdown_enabled(self):
        self.transaction.open_edit_first()

        dropdown = self.transaction.party_dropdown("buyer")

        expect(dropdown).to_be_visible()
        expect(dropdown).not_to_have_class(
            re.compile(r"\bant-select-disabled\b")
        )

        combobox = dropdown.get_by_role("combobox")
        expect(combobox).to_be_enabled()

    def test_edit_vendor_dropdown_opens(self):
        self.transaction.open_edit_first()

        self.transaction.open_dropdown(
            "sellerClientIds"
        )

        expect(
            self.transaction.visible_options().first
        ).to_be_visible()

    def test_edit_buyer_dropdown_opens(self):
        self.transaction.open_edit_first()

        self.transaction.open_dropdown(
            "buyerClientIds"
        )

        expect(
            self.transaction.visible_options().first
        ).to_be_visible()

    def test_edit_seller_tab(self):
        self.transaction.open_edit_first()

        self.transaction.select_party_tab("Seller")

    def test_edit_buyer_tab(self):
        self.transaction.open_edit_first()

        self.transaction.select_party_tab("Buyer")

    def test_edit_connected_party_table_headers(self):
        self.transaction.open_edit_first()

        headers = self.transaction.party_table_headers()

        for text in (
            "Legal Name",
            "Client ID",
            "Role",
        ):
            expect(
                headers.get_by_text(text, exact=True)
            ).to_be_visible()

    def test_edit_buyer_selection(self):
        view = self.transaction
        view.open_edit_first()
        excluded = view.party_tags("seller").all_inner_texts() + view.party_tags("buyer").all_inner_texts()
        view.select_first_party_for_test("buyer", exclude_names=excluded)
        view.cancel_modal()

    # ==========================================
    # Edit Transaction - Supporting Documents
    # ==========================================

    def test_edit_supporting_document_heading(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.edit_modal.get_by_text(
                "Supporting Document (if any)",
                exact=True,
            )
        ).to_be_visible()

    def test_edit_add_document_button(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.document_button()
        ).to_be_visible()

    def test_edit_add_document_plus_icon(self):
        self.transaction.open_edit_first()

        expect(
            self.transaction.document_button().locator(
                "i.fa-plus"
            )
        ).to_be_visible()

    def test_edit_add_document_row(self):
        self.transaction.open_edit_first()

        self.transaction.add_document_row()

        expect(
            self.transaction.document_uploaders().last
        ).to_be_visible()

    # CORRECTED TEST 1
    def test_edit_choose_file_button(self):
        self.transaction.open_edit_first()
        self.transaction.add_document_row()

        uploader = self.transaction.document_uploaders().last

        expect(uploader).to_be_visible()

        expect(
            uploader.get_by_role(
                "button",
                name="Choose File"
            )
        ).to_be_visible()

    # CORRECTED TEST 2
    def test_edit_document_file_types(self):
        self.transaction.open_edit_first()
        self.transaction.add_document_row()

        uploader = self.transaction.document_uploaders().last

        expect(uploader).to_be_visible()

        expect(
            uploader.get_by_text(
                re.compile(
                    r"PDF,\s*PNG,\s*JPG\s*or\s*JPEG"
                )
            )
        ).to_be_visible()

    # CORRECTED TEST 3
    def test_edit_document_max_size(self):
        self.transaction.open_edit_first()
        self.transaction.add_document_row()

        uploader = self.transaction.document_uploaders().last

        expect(uploader).to_be_visible()

        expect(
            uploader.get_by_text(
                re.compile(r"max\.\s*10MB")
            )
        ).to_be_visible()

    # ==========================================
    # Add Transaction - Modal
    # ==========================================

    def test_add_transaction_opens(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal
        ).to_be_visible()

    def test_add_transaction_title(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.locator(
                ".modal-z-title h6"
            ).first
        ).to_have_text("Add Transaction")

    def test_add_close_icon(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.locator(
                ":scope > .modal-z-bg > .modal-z-card > "
                "button.modal-z-close i.fa-times-circle"
            ).first
        ).to_be_visible()

    def test_add_close_button(self):
        self.transaction.open_add_modal()

        self.transaction.close_modal()

        expect(
            self.transaction.add_modal
        ).to_be_hidden()

    def test_add_cancel_button(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.locator(
                "button.modal-z-secondary-btn"
            )
        ).to_have_text("Cancel")

    def test_add_cancel_closes_popup(self):
        self.transaction.open_add_modal()

        self.transaction.cancel_modal()

        expect(
            self.transaction.add_modal
        ).to_be_hidden()

    def test_add_submit_button(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.locator(
                "button.modal-z-primary-btn"
            )
        ).to_have_text("Add Transaction")

    def test_add_transaction_details_heading(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.get_by_text(
                "Transaction Details",
                exact=True,
            )
        ).to_be_visible()

    def test_add_connected_party_heading(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.get_by_text(
                "Connected Party Details",
                exact=True,
            )
        ).to_be_visible()

    # ==========================================
    # Add Transaction - Form Labels
    # ==========================================

    @pytest.mark.parametrize(
        "field_id,label",
        list(TransactionPage.FORM_FIELDS.items()),
    )
    def test_add_field_labels(self, field_id, label):
        self.transaction.open_add_modal()

        expect(
            self.transaction.field_label(field_id)
        ).to_contain_text(label)

    # ==========================================
    # Add Transaction - Required Fields
    # ==========================================

    @pytest.mark.parametrize(
        "field_id",
        TransactionPage.REQUIRED_FIELDS,
    )
    def test_add_required_fields(self, field_id):
        self.transaction.open_add_modal()

        self.transaction.verify_required(field_id)

    # ==========================================
    # Add Transaction - Property Address
    # ==========================================

    def test_add_property_address_visible(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.input_for("property")
        ).to_be_visible()

    def test_add_property_address_placeholder(self):
        self.transaction.open_add_modal()
        expect(self.transaction.field("property").get_by_text("Address, unit, plot", exact=True)).to_be_visible()

    def test_add_property_address_editable(self):
        self.transaction.open_add_modal()

        self.transaction.fill_field(
            "property",
            "Automation Test Address",
        )

        expect(
            self.transaction.input_for("property")
        ).to_have_value(
            "Automation Test Address"
        )

    # ==========================================
    # Add Transaction - Property Type
    # ==========================================

    def test_add_property_type_dropdown_visible(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.dropdown_for(
                "propertyType"
            )
        ).to_be_visible()

    def test_add_property_type_options_visible(self):
        self.transaction.open_add_modal()

        self.transaction.open_dropdown(
            "propertyType"
        )

        for property_type in TransactionPage.PROPERTY_TYPES:
            expect(
                self.transaction.visible_options().filter(
                    has_text=re.compile(
                        r"^\s*"
                        + re.escape(property_type)
                        + r"\s*$",
                        re.IGNORECASE,
                    )
                ).first
            ).to_be_visible()

    @pytest.mark.parametrize(
        "property_type",
        TransactionPage.PROPERTY_TYPES,
    )
    def test_add_property_type_selectable(
        self,
        property_type,
    ):
        self.transaction.open_add_modal()

        self.transaction.select_option(
            "propertyType",
            property_type,
        )

        assert (
            self.transaction.selected_option(
                "propertyType"
            ) == property_type
        )

    # ==========================================
    # Add Transaction - Payment Method
    # ==========================================

    def test_add_payment_method_dropdown_visible(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.dropdown_for(
                "paymentMethod"
            )
        ).to_be_visible()

    def test_add_payment_method_options_visible(self):
        self.transaction.open_add_modal()

        self.transaction.open_dropdown(
            "paymentMethod"
        )

        for payment in TransactionPage.PAYMENT_METHODS:
            expect(
                self.transaction.visible_options().filter(
                    has_text=re.compile(
                        r"^\s*"
                        + re.escape(payment)
                        + r"\s*$",
                        re.IGNORECASE,
                    )
                ).first
            ).to_be_visible()

    @pytest.mark.parametrize(
        "payment",
        TransactionPage.PAYMENT_METHODS,
    )
    def test_add_payment_method_selectable(
        self,
        payment,
    ):
        self.transaction.open_add_modal()

        self.transaction.select_option(
            "paymentMethod",
            payment,
        )

        assert (
            self.transaction.selected_option(
                "paymentMethod"
            ) == payment
        )

    # ==========================================
    # Add Transaction - Currency
    # ==========================================

    def test_add_currency_dropdown_visible(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.dropdown_for(
                "currency"
            )
        ).to_be_visible()

    def test_add_currency_default_value(self):
        self.transaction.open_add_modal()

        selected = self.transaction.selected_option(
            "currency"
        )

        assert selected.startswith("AUD"), (
            f"Expected AUD as default currency, "
            f"got {selected!r}"
        )

    def test_add_currency_options_visible(self):
        self.transaction.open_add_modal()

        self.transaction.open_dropdown(
            "currency"
        )

        options = self.transaction.visible_options()

        expect(
            options.first
        ).to_be_visible()

        option_text = " ".join(
            options.all_inner_texts()
        )

        assert "AUD" in option_text, (
            "AUD option not found"
        )

    @pytest.mark.parametrize(
        "currency",
        TransactionPage.CURRENCY_CODES,
    )
    def test_add_currency_selectable(self, currency):
        self.transaction.open_add_modal()

        self.transaction.select_currency(currency)

        selected = self.transaction.selected_option(
            "currency"
        )

        assert selected.startswith(currency), (
            f"Expected {currency}, got {selected!r}"
        )

    # ==========================================
    # Add Transaction - Amount Fields
    # ==========================================

    @pytest.mark.parametrize(
        "field_id",
        ["propertyValue", "amount"],
    )
    def test_add_amount_fields_visible(self, field_id):
        self.transaction.open_add_modal()

        expect(
            self.transaction.input_for(field_id)
        ).to_be_visible()

    @pytest.mark.parametrize(
        "field_id",
        ["propertyValue", "amount"],
    )
    def test_add_amount_fields_editable(self, field_id):
        self.transaction.open_add_modal()

        self.transaction.fill_field(
            field_id,
            "5000",
        )

        expect(
            self.transaction.input_for(field_id)
        ).to_have_value("5000")

    # ==========================================
    # Add Transaction - Date
    # ==========================================

    def test_add_date_input_visible(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.active_modal.locator(
                'input[placeholder="Select date and time"]'
            )
        ).to_be_visible()

    def test_add_date_placeholder(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.active_modal.locator(
                'input[placeholder="Select date and time"]'
            )
        ).to_have_attribute(
            "placeholder",
            "Select date and time",
        )

    def test_add_calendar_icon(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.active_modal.locator(
                ".custom-datepicker .anticon-calendar"
            )
        ).to_be_visible()

    def test_add_date_calendar_opens(self):
        self.transaction.open_add_modal()

        self.transaction.active_modal.locator(
            'input[placeholder="Select date and time"]'
        ).click()

        expect(
            self.transaction.calendar_popup()
        ).to_be_visible()

    def test_add_date_selectable(self):
        self.transaction.open_add_modal()

        self.transaction.select_form_date(
            date.today().isoformat()
        )

        expect(
            self.transaction.active_modal.locator(
                'input[placeholder="Select date and time"]'
            )
        ).not_to_have_value("")

    # ==========================================
    # Add Transaction - Connected Parties
    # ==========================================

    def test_add_vendor_dropdown_visible(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.party_dropdown("seller")
        ).to_be_visible()

    def test_add_buyer_dropdown_visible(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.party_dropdown("buyer")
        ).to_be_visible()

    def test_add_vendor_options_visible(self):
        self.transaction.open_add_modal()

        self.transaction.open_dropdown(
            "sellerClientIds"
        )

        expect(
            self.transaction.visible_options().first
        ).to_be_visible(timeout=15000)

    def test_add_buyer_options_visible(self):
        self.transaction.open_add_modal()

        self.transaction.open_dropdown(
            "buyerClientIds"
        )

        expect(
            self.transaction.visible_options().first
        ).to_be_visible(timeout=15000)

    def test_add_seller_selectable(self):
        self.transaction.open_add_modal()

        seller = os.getenv(
            "TEST_TRANSACTION_SELLER",
            tenant_data('TEST_TRANSACTION_SELLER', "Mia Perera"),
        )

        self.transaction.select_party(
            "seller",
            seller,
        )

        expect(
            self.transaction.party_tags("seller")
        ).to_contain_text(seller)

    def test_add_buyer_selectable(self):
        self.transaction.open_add_modal()

        buyer = os.getenv(
            "TEST_TRANSACTION_BUYER",
            tenant_data('TEST_TRANSACTION_BUYER', "Donald J Trump"),
        )

        self.transaction.select_party(
            "buyer",
            buyer,
        )

        expect(
            self.transaction.party_tags("buyer")
        ).to_contain_text(buyer)

    def test_add_seller_removable(self):
        self.transaction.open_add_modal()

        seller = os.getenv(
            "TEST_TRANSACTION_SELLER",
            tenant_data('TEST_TRANSACTION_SELLER', "Mia Perera"),
        )

        self.transaction.select_party(
            "seller",
            seller,
        )

        before = self.transaction.party_tags(
            "seller"
        ).count()

        assert before > 0

        self.transaction.remove_last_party("seller")

        expect(
            self.transaction.party_tags("seller")
        ).to_have_count(before - 1)

    def test_add_buyer_removable(self):
        self.transaction.open_add_modal()

        buyer = os.getenv(
            "TEST_TRANSACTION_BUYER",
            tenant_data('TEST_TRANSACTION_BUYER', "Donald J Trump"),
        )

        self.transaction.select_party(
            "buyer",
            buyer,
        )

        before = self.transaction.party_tags(
            "buyer"
        ).count()

        assert before > 0

        self.transaction.remove_last_party("buyer")

        expect(
            self.transaction.party_tags("buyer")
        ).to_have_count(before - 1)

    # ==========================================
    # Add Transaction - Party Details
    # ==========================================

    def test_add_seller_tab(self):
        self.transaction.open_add_modal()

        seller = os.getenv(
            "TEST_TRANSACTION_SELLER",
            tenant_data('TEST_TRANSACTION_SELLER', "Mia Perera"),
        )

        self.transaction.select_party(
            "seller",
            seller,
        )

        self.transaction.select_party_tab("Seller")

    def test_add_buyer_tab(self):
        self.transaction.open_add_modal()

        buyer = os.getenv(
            "TEST_TRANSACTION_BUYER",
            tenant_data('TEST_TRANSACTION_BUYER', "Donald J Trump"),
        )

        self.transaction.select_party(
            "buyer",
            buyer,
        )

        self.transaction.select_party_tab("Buyer")

    def test_add_party_table_headers(self):
        self.transaction.open_add_modal()

        buyer = os.getenv(
            "TEST_TRANSACTION_BUYER",
            tenant_data('TEST_TRANSACTION_BUYER', "Donald J Trump"),
        )

        self.transaction.select_party(
            "buyer",
            buyer,
        )

        headers = self.transaction.party_table_headers()

        for header in (
            "Legal Name",
            "Client ID",
            "Role",
        ):
            expect(
                headers.get_by_text(
                    header,
                    exact=True,
                )
            ).to_be_visible()

    # ==========================================
    # Add Transaction - Supporting Documents
    # ==========================================

    def test_add_supporting_document_heading(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.get_by_text(
                "Supporting Document (if any)",
                exact=True,
            )
        ).to_be_visible()

    def test_add_document_button_visible(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.document_button()
        ).to_be_visible()

    def test_add_document_plus_icon(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.document_button().locator(
                "i.fa-plus"
            )
        ).to_be_visible()

    def test_add_document_row(self):
        self.transaction.open_add_modal()

        self.transaction.add_document_row()

        expect(
            self.transaction.document_uploaders().last
        ).to_be_visible()

    def test_add_choose_file_button(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.get_by_role(
                "button",
                name="Choose File",
            ).first
        ).to_be_visible()

    def test_add_document_file_types(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.get_by_text(
                re.compile(
                    r"PDF,\s*PNG,\s*JPG\s*or\s*JPEG"
                )
            ).first
        ).to_be_visible()

    def test_add_document_max_size(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.add_modal.get_by_text(
                re.compile(r"max\.\s*10MB")
            ).first
        ).to_be_visible()

    def test_add_document_multiple_rows(self):
        self.transaction.open_add_modal()

        initial = (
            self.transaction.document_uploaders().count()
        )

        self.transaction.add_document_row()
        self.transaction.add_document_row()

        expect(
            self.transaction.document_uploaders()
        ).to_have_count(initial + 2)

    # ==========================================
    # Add Transaction - Form Validation
    # ==========================================

    def test_add_property_address_empty_initially(self):
        self.transaction.open_add_modal()

        expect(
            self.transaction.input_for("property")
        ).to_have_value("")

    def test_add_property_address_accepts_text(self):
        self.transaction.open_add_modal()

        address = "Automation Property Test 123"

        self.transaction.fill_field(
            "property",
            address,
        )

        expect(
            self.transaction.input_for("property")
        ).to_have_value(address)

    def test_add_sale_value_accepts_numbers(self):
        self.transaction.open_add_modal()

        self.transaction.fill_field(
            "propertyValue",
            "100000",
        )

        expect(
            self.transaction.input_for("propertyValue")
        ).to_have_value("100000")

    def test_add_deposit_amount_accepts_numbers(self):
        self.transaction.open_add_modal()

        self.transaction.fill_field(
            "amount",
            "25000",
        )

        expect(
            self.transaction.input_for("amount")
        ).to_have_value("25000")

    def test_add_property_type_required(self):
        self.transaction.open_add_modal()

        self.transaction.verify_required(
            "propertyType"
        )

    def test_add_payment_method_required(self):
        self.transaction.open_add_modal()

        self.transaction.verify_required(
            "paymentMethod"
        )

    def test_add_currency_required(self):
        self.transaction.open_add_modal()

        self.transaction.verify_required(
            "currency"
        )

    def test_add_date_required(self):
        self.transaction.open_add_modal()

        self.transaction.verify_required(
            "date"
        )

    # ==========================================
    # Final UI Verification
    # ==========================================

    def test_add_modal_remains_open_when_editing(self):
        self.transaction.open_add_modal()

        self.transaction.fill_field(
            "property",
            "Temporary Automation Address",
        )

        expect(
            self.transaction.add_modal
        ).to_be_visible()

    def test_add_cancel_discards_unsaved_changes(self):
        self.transaction.open_add_modal()

        self.transaction.fill_field(
            "property",
            "Unsaved Automation Address",
        )

        self.transaction.cancel_modal()

        self.transaction.open_add_modal()

        expect(
            self.transaction.input_for("property")
        ).to_have_value("")

    def test_edit_cancel_discards_unsaved_changes(self):
        transaction_id = self.transaction.open_edit_first()
        original = self.transaction.selected_option("property")
        assert original, "Existing property selection missing"
        original_type = self.transaction.selected_option("propertyType")
        assert original_type, "Existing property type missing"
        changed_type = "Commercial" if original_type != "Commercial" else "Residential"
        self.transaction.select_option("propertyType", changed_type)
        self.transaction.cancel_modal()
        self.transaction.open_edit(transaction_id)
        self.transaction.expect_selected_property(original)
        assert self.transaction.selected_option("propertyType") == original_type
        self.transaction.cancel_modal()



# ============================================================
# Opt-in functional / negative / export regression
# Existing 201 collected cases above are unchanged.
# ============================================================

import uuid


@pytest.fixture
def transaction_write_gate():
    if os.getenv("TRANSACTIONS_ALLOW_WRITES") != "1":
        pytest.skip("Set TRANSACTIONS_ALLOW_WRITES=1 for disposable QA writes")
    if os.getenv("TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED") != "1":
        pytest.skip(
            "Confirm the Transactions module uses disposable QA data: "
            "TRANSACTIONS_DISPOSABLE_DATA_CONFIRMED=1"
        )


@pytest.fixture
def transaction_functional(page: Page, base_url: str):
    email = os.getenv("TEST_EMAIL")
    password = os.getenv("TEST_PASSWORD")
    assert email and password, "Set TEST_EMAIL and TEST_PASSWORD"
    login = LoginPage(page)
    login.open(base_url)
    login.enter_email(email)
    login.enter_password(password)
    login.click_login()
    expect(page).to_have_url(
        re.compile(tenant_text(r".*/nolimit/app/home/?$")), timeout=60000
    )
    view = TransactionPage(page)
    view.open()
    return view


def _qa_address():
    return "QA-TRANSACTIONS-" + uuid.uuid4().hex[:12].upper()


@pytest.mark.ui
class TestTransactionExtendedReadOnly:
    def test_negative_search_nonexistent_transaction(self, transaction_functional):
        view = transaction_functional
        query = "QA-NO-MATCH-" + uuid.uuid4().hex.upper()
        view.search(query)
        expect(view.rows).to_have_count(0, timeout=20000)

    def test_positive_search_clear_restores_input(self, transaction_functional):
        view = transaction_functional
        view.search("QA-TEMP-SEARCH")
        view.clear_search()
        expect(view.search_input).to_have_value("")

    def test_positive_export_download(self, transaction_functional):
        view = transaction_functional
        view.export_button.click()
        dialog = view.page.locator(".modal-z-card").filter(
            has=view.page.locator(".modal-z-title h6", has_text="Export Transactions")
        ).filter(visible=True).last
        expect(dialog).to_be_visible(timeout=15000)
        expect(dialog.get_by_text("Current page only", exact=True)).to_be_visible()
        expect(dialog.get_by_text("All data", exact=True)).to_be_visible()
        # Current page may contain zero records; choose All data for a meaningful export.
        dialog.get_by_text("All data", exact=True).click()
        confirm = dialog.locator("button.primary-btn").filter(has_text="Export")
        expect(confirm).to_be_enabled()
        with view.page.expect_download(timeout=60000) as download_info:
            confirm.click()
        download = download_info.value
        assert download.suggested_filename.lower().endswith((".xlsx", ".xls", ".csv"))
        assert download.failure() is None


@pytest.mark.ui
class TestTransactionExtendedWrite:
    def test_positive_create_transaction_end_to_end(
        self, transaction_functional, transaction_write_gate
    ):
        view = transaction_functional
        created = view.create_disposable_transaction(_qa_address())
        assert created["record"]["property"] == created["address"]
        assert created["id"]

    def test_positive_edit_transaction_persists(self, transaction_functional, transaction_write_gate):
        view = transaction_functional
        created = view.create_disposable_transaction(_qa_address())
        view.open_edit(created["id"])
        view.fill_field("propertyValue", "123456.78")
        view.submit_modal()
        view.page.reload(wait_until="domcontentloaded")
        view.open_edit(created["id"])
        assert Decimal(view.field_value("propertyValue")) == Decimal("123456.78")

    def test_negative_empty_form_is_rejected(self, transaction_functional, transaction_write_gate):
        view = transaction_functional
        view.open_add_modal()
        view.assert_rejected("Some fields are missing!")
        for message in ("Property Address is required", "Property Type is required", "Date is required"):
            expect(view.add_modal.get_by_text(message, exact=True)).to_be_visible()

    @pytest.mark.parametrize("field", ["propertyValue", "amount"])
    def test_negative_amount_input_validation(self, transaction_functional, field):
        view = transaction_functional
        view.open_add_modal()
        control = view.input_for(field)
        control.press_sequentially("abc")
        expect(control).to_have_value("")


@pytest.mark.ui
class TestTransactionConfirmedRules:
    @pytest.mark.parametrize("missing", ["property", "propertyType", "date"])
    def test_negative_missing_required_field(self, transaction_functional, transaction_write_gate, missing):
        v = transaction_functional
        v.open_add_modal()
        if missing != "property":
            v.select_new_property(_qa_address())
        if missing != "propertyType":
            v.select_option("propertyType", "Residential")
        if missing != "date":
            v.select_form_date(date.today().isoformat())
        v.assert_rejected("Some fields are missing!")
        expect(v.field(missing).get_by_text(v.FORM_FIELDS[missing] + " is required", exact=True)).to_be_visible()

    @pytest.mark.parametrize("field,value", [("propertyValue", "-100"), ("amount", "-50"), ("amount", "-0.01")])
    @pytest.mark.parametrize("mode", ["add", "edit"])
    def test_negative_financial_submission(self, transaction_functional, transaction_write_gate, field, value, mode):
        v = transaction_functional
        address = _qa_address()
        if mode == "edit":
            created = v.create_disposable_transaction(address)
            v.open_edit(created["id"])
            original = v.field_value(field)
        else:
            v.open_add_modal()
            v.fill_transaction_details(address, sale_value="100", deposit="50", transaction_date=date.today().isoformat())
            seller = v.select_first_party_for_test("seller")
            v.select_first_party_for_test("buyer", exclude_names=(seller,))
        v.fill_field(field, value)
        if field == "amount":
            v.assert_rejected("Amount must be a positive number")
        else:
            v.active_modal.locator("button.modal-z-primary-btn").click()
            # Exact sale-value error wording is not yet confirmed.
            expect(v.page.get_by_text(re.compile(r"positive number", re.I)).filter(visible=True).first).to_be_visible(timeout=15000)
            expect(v.active_modal).to_be_visible()
        v.cancel_modal()
        if mode == "edit":
            v.page.reload(wait_until="domcontentloaded")
            v.open_edit(created["id"])
            expect(v.input_for(field)).to_have_value(original, timeout=20000)
        else:
            v.search(address)
            expect(v.table.locator(".ant-empty")).to_be_visible(timeout=20000)

    @pytest.mark.parametrize("sale,deposit", [("100.55","10.25"),("",""),("0.01","0.01"),("100","100"),("100","")])
    def test_positive_financial_boundaries(self, transaction_functional, transaction_write_gate, sale, deposit):
        v = transaction_functional
        created = v.create_disposable_transaction(_qa_address(), sale_value=sale, deposit=deposit)
        v.page.reload(wait_until="domcontentloaded")
        v.open_edit(created["id"])
        for field, expected in (("propertyValue", sale), ("amount", deposit)):
            actual = v.field_value(field)
            assert Decimal(actual or "0") == Decimal(expected or "0")

    def test_negative_create_transaction_with_zero_amounts(self, transaction_functional, transaction_write_gate):
        v = transaction_functional
        address = _qa_address()
        v.open_add_modal()
        v.fill_transaction_details(address=address, sale_value="0", deposit="0")
        v.select_valid_form_date_for_test()
        seller = v.select_first_party_for_test("seller")
        buyer = v.select_first_party_for_test("buyer", exclude_names=(seller,))
        assert seller.casefold() != buyer.casefold()
        v.verify_party_details_for_test("seller", seller)
        v.verify_party_details_for_test("buyer", buyer)
        expect(v.add_modal).to_be_visible()
        expect(v.edit_modal).to_have_count(0)
        v.expect_selected_property(address)
        expect(v.input_for("propertyValue")).to_have_value("0")
        expect(v.input_for("amount")).to_have_value("0")
        expect(v.add_modal.get_by_role("button", name="Add Transaction", exact=True)).to_be_enabled()
        v.assert_rejected("Amount must be a positive number")
        v.cancel_modal()
        v.page.reload(wait_until="domcontentloaded")
        v.search(address)
        expect(v.table.locator(".ant-empty")).to_be_visible(timeout=20000)

    def test_negative_edit_positive_amounts_to_zero(self, transaction_functional, transaction_write_gate):
        v = transaction_functional
        created = v.create_disposable_transaction(_qa_address(), sale_value="100", deposit="50")
        v.open_edit(created["id"])
        v.fill_field("propertyValue", "0")
        v.fill_field("amount", "0")
        v.assert_rejected("Amount must be a positive number")
        v.cancel_modal()
        v.page.reload(wait_until="domcontentloaded")
        v.open_edit(created["id"])
        assert Decimal(v.field_value("propertyValue")) == Decimal("100")
        assert Decimal(v.field_value("amount")) == Decimal("50")
        v.cancel_modal()

    def test_positive_existing_property_opens_edit(self, transaction_functional):
        v = transaction_functional
        record = v.get_current_records()[0]
        v.open_add_modal()
        v.dropdown_for("property").click()
        v.input_for("property").fill(record["property"])
        option = v.visible_options().filter(has_text=re.compile(r"^" + re.escape(record["property"]) + r"$"))
        expect(option).to_be_visible(timeout=20000)
        option.click()
        expect(v.page.get_by_text("Existing transaction found for this property. You are now editing it.", exact=True)).to_be_visible()
        expect(v.edit_modal).to_be_visible()
        assert v.selected_option("property") == record["property"]
        expect(v.edit_modal.get_by_role("button", name="Save Changes", exact=True)).to_be_visible()
        v.cancel_modal()

    def test_negative_future_date_disabled(self, transaction_functional):
        v = transaction_functional
        v.open_add_modal()
        tomorrow = date.today() + timedelta(days=1)
        v.input_for("date").click()
        popup = v.calendar_popup()
        if tomorrow.month != date.today().month:
            popup.locator(".ant-picker-header-next-btn").first.click()
        expect(popup.locator(f'td.ant-picker-cell-in-view[title="{tomorrow.isoformat()}"]')).to_have_class(re.compile(r"\bant-picker-cell-disabled\b"))

    @pytest.mark.parametrize("first,second", [("seller","buyer"),("buyer","seller")])
    def test_negative_same_client_both_roles(self, transaction_functional, transaction_write_gate, first, second):
        v = transaction_functional
        created = v.create_disposable_transaction(_qa_address())
        v.open_edit(created["id"])
        name = created[first]
        v.remove_last_party(second)
        search = v.party_dropdown(second).get_by_role("combobox")
        search.click()
        search.fill(name)
        match = v.visible_options().filter(has_text=re.compile(r"^\s*" + re.escape(name) + r"\s*$")).filter(visible=True)
        expect(match).to_have_count(1, timeout=15000)
        match.click()
        expect(v.party_tags(second).filter(has_text=name)).to_be_visible()
        search.press("Escape")
        v.assert_rejected("A client cannot be both a buyer and a seller in the same transaction.")
        v.cancel_modal()
        v.page.reload(wait_until="domcontentloaded")
        v.open_edit(created["id"])
        for role in ("seller", "buyer"):
            expect(v.party_tags(role)).to_have_count(1)
            expect(v.party_tags(role)).to_contain_text(created[role])
        v.cancel_modal()


    @pytest.mark.parametrize("scope", ["Current page only", "All data"])
    def test_positive_export_excel_content(self, transaction_functional, scope):
        from openpyxl import load_workbook
        v = transaction_functional
        records = v.get_all_records() if scope == "All data" else v.get_current_records()
        if scope == "All data":
            v.page.reload(wait_until="domcontentloaded")
            v.wait_for_table_ready()
        v.export_button.click()
        dialog = v.page.locator(".modal-z-card").filter(has=v.page.get_by_text("Export Transactions", exact=True)).filter(visible=True).last
        dialog.get_by_text(scope, exact=True).click()
        with v.page.expect_download(timeout=60000) as info:
            dialog.locator("button.primary-btn").filter(has_text="Export").click()
        download = info.value
        assert download.failure() is None
        assert download.suggested_filename.lower().endswith(".xlsx")
        with open(download.path(), "rb") as source:
            workbook = load_workbook(BytesIO(source.read()), read_only=True, data_only=True)
        try:
            rows = list(workbook.active.values)
            assert rows
            ids = {str(cell).strip() for row in rows for cell in row if cell is not None}
            assert all(r["id"] in ids for r in records)
            if scope == "Current page only":
                assert {x for x in ids if re.fullmatch(r"TR-\d+", x)} == {r["id"] for r in records}
        finally:
            workbook.close()

    def test_positive_flag_tooltip(self, transaction_functional):
        v = transaction_functional
        flag = v.rows.locator("i.fa-flag").first
        if not flag.count():
            pytest.skip("No flagged transaction on current page; threshold not confirmed")
        flag.hover()
        expect(v.page.get_by_text("Flagged as suspected (exceeds transaction limit)", exact=True)).to_be_visible()

    @pytest.mark.parametrize("ext,mime", [("png","image/png"),("jpg","image/jpeg"),("jpeg","image/jpeg"),("pdf","application/pdf")])
    def test_positive_document_upload_and_delete(self, transaction_functional, transaction_write_gate, ext, mime):
        v = transaction_functional
        created = v.create_disposable_transaction(_qa_address())
        v.open_edit(created["id"])
        buffer = BytesIO()
        if ext == "pdf":
            from pathlib import Path
            from pypdf import PdfReader

            pdf_path = (Path(__file__).resolve().parents[2]
                        / "test_data" / "transactions" / "transaction_upload_sample.pdf")
            assert pdf_path.is_file(), f"Missing QA PDF fixture: {pdf_path}"
            pdf_bytes = pdf_path.read_bytes()
            assert pdf_bytes.startswith(b"%PDF-")
            assert pdf_bytes.rstrip().endswith(b"%%EOF")
            assert len(pdf_bytes) <= 10 * 1024 * 1024, "QA PDF exceeds 10 MB"
            reader = PdfReader(BytesIO(pdf_bytes), strict=True)
            assert not reader.is_encrypted, "QA PDF fixture is encrypted"
            assert len(reader.pages) >= 1, "QA PDF fixture has no pages"
            buffer.write(pdf_bytes)
            print(f"Validated unencrypted PDF fixture: {pdf_path.name} ({len(pdf_bytes)} bytes)")
        else:
            from PIL import Image, ImageDraw
            img = Image.new("RGB", (800, 600), "white")
            ImageDraw.Draw(img).text((50, 50), "QA synthetic document", fill="black")
            img.save(buffer, format="PNG" if ext == "png" else "JPEG")
        uploader = v.document_uploaders().first
        payload = dict(name="qa-document." + ext, mimeType=mime, buffer=buffer.getvalue())
        with v.page.expect_response(lambda r: urlsplit(r.url).path.rstrip("/") == "/api/v1/documents/upload" and r.request.method == "POST", timeout=60000) as upload:
            with v.page.expect_file_chooser(timeout=10000) as chooser:
                uploader.get_by_role("button", name="Choose File").click()
            chooser.value.set_files(payload)
        response = upload.value
        assert response.status == 201, f"Upload rejected: HTTP {response.status}; {v.safe_error_summary(response)}"
        body = response.json()
        assert body.get("success") is True
        data = body["data"]
        assert data.get("refId") and data.get("fileName")
        filename = uploader.get_by_text(data["fileName"], exact=True)
        expect(filename).to_be_visible(timeout=30000)
        for title in ("Reupload", "View", "Download", "Delete"):
            expect(uploader.locator(f'button[title="{title}"]')).to_be_visible()
        v.submit_modal()
        v.page.reload(wait_until="domcontentloaded")
        v.open_edit(created["id"])
        # The reopened modal may render the same filename more than once.
        # Scope the action to a visible uploader containing this exact file.
        filename = v.active_modal.get_by_text(data["fileName"], exact=True)
        expect(filename.filter(visible=True).first).to_be_visible(timeout=30000)
        matching_uploaders = v.document_uploaders().filter(visible=True).filter(
            has=v.page.get_by_text(data["fileName"], exact=True)
        )
        delete_buttons = matching_uploaders.locator('button[title="Delete"]').filter(visible=True)
        expect(delete_buttons.first).to_be_enabled(timeout=15000)
        delete_buttons.first.click()
        # Do not hide a genuine duplicate or incomplete removal by checking
        # only the first matching filename.
        expect(filename.filter(visible=True)).to_have_count(0, timeout=15000)
        v.submit_modal()
        v.page.reload(wait_until="domcontentloaded")
        v.open_edit(created["id"])
        expect(v.active_modal.get_by_text(data["fileName"], exact=True).filter(visible=True)).to_have_count(0, timeout=30000)
        expect(v.document_uploaders().locator('button[title="Delete"]').filter(visible=True)).to_have_count(0)
        v.cancel_modal()


    def test_negative_direct_access_without_login(self, page, base_url):
        url = urlsplit(base_url)
        page.goto(tenant_text(f"{url.scheme}://{url.netloc}/nolimit/app/transaction-activities"), wait_until="domcontentloaded", timeout=60000)
        expect(page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:\?.*)?$")), timeout=30000)
        expect(page.get_by_role("heading", name="Log in", exact=True)).to_be_visible()

    def test_negative_access_after_logout(self, transaction_functional):
        v = transaction_functional
        protected = v.page.url
        v.page.locator('button[title="Logout"]').click()
        with v.page.expect_response(lambda r: urlsplit(r.url).path.rstrip("/") == "/api/v1/auth/logout" and r.request.method == "POST", timeout=30000) as response:
            v.page.get_by_role("button", name="Yes, Logout", exact=True).click()
        assert response.value.ok
        response.value.finished()
        expect(v.page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:\?.*)?$")), timeout=30000)
        v.page.goto(protected, wait_until="domcontentloaded", timeout=60000)
        expect(v.page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:\?.*)?$")), timeout=30000)
