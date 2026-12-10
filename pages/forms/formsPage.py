from config.tenant_loader import tenant_text, tenant_data

import re
import json
from datetime import datetime
from urllib.parse import urlsplit

from playwright.sync_api import Page, expect


class FormsPage:

    PATH = tenant_text("/nolimit/app/property-agent-forms")

    HEADERS = (
        "Property Address",
        "Form",
        "Involved Parties",
        "Created Date",
        "Last Updated Date",
    )

    def __init__(self, page: Page):
        self.page = page
        self.main = page.locator("main")

    # ==========================================================
    # PAGE LOCATORS
    # ==========================================================

    @property
    def heading(self):
        return self.main.get_by_role(
            "heading", name="Forms", exact=True
        )

    @property
    def navigation_link(self):
        return self.page.get_by_role(
            "link", name=re.compile(r"\bForms$")
        )

    @property
    def saved_forms_tab(self):
        return self.main.locator(".tab-z-option").filter(
            has=self.page.get_by_text(
                "Saved Forms", exact=True
            )
        )

    @property
    def completed_forms_tab(self):
        return self.main.locator(".tab-z-option").filter(
            has=self.page.get_by_text(
                "Completed Forms", exact=True
            )
        )

    @property
    def active_tab(self):
        return self.main.locator(".tab-z-option.active")

    @property
    def new_form_button(self):
        return self.main.get_by_role(
            "button", name=re.compile(r"New\s+Form$")
        )

    @property
    def new_form_icon(self):
        return self.new_form_button.locator("i.fa-plus")

    # ==========================================================
    # TABLE LOCATORS
    # ==========================================================

    @property
    def forms_table(self):
        return self.main.locator("table:visible").filter(
            has=self.page.get_by_role(
                "columnheader",
                name="Property Address",
                exact=True,
            )
        )

    @property
    def rows(self):
        return self.forms_table.locator(
            "tbody tr.ant-table-row[data-row-key]:visible"
        )

    @property
    def loading_spinner(self):
        return self.main.locator(
            ".ant-spin-spinning:visible"
        )

    @property
    def empty_state(self):
        return self.forms_table.locator(
            "tr.ant-table-placeholder .ant-empty-description"
        )

    # ==========================================================
    # PAGINATION LOCATORS
    # ==========================================================

    @property
    def pagination(self):
        return self.main.locator(
            "ul.ant-pagination:visible"
        )

    @property
    def previous_page(self):
        return self.pagination.locator(
            "li.ant-pagination-prev"
        )

    @property
    def next_page(self):
        return self.pagination.locator(
            "li.ant-pagination-next"
        )

    @property
    def active_page(self):
        return self.pagination.locator(
            ".ant-pagination-item-active"
        )

    @property
    def page_numbers(self):
        return self.pagination.locator(
            "li.ant-pagination-item"
        )

    @property
    def back_to_forms(self):
        return self.main.get_by_text(
            "Back to forms", exact=True
        )

    # ==========================================================
    # PAGE NAVIGATION
    # ==========================================================

    def open(self, base_url):
        parsed = urlsplit(base_url)

        url = (
            f"{parsed.scheme}://{parsed.netloc}"
            f"{self.PATH}"
        )

        self.page.goto(
            url,
            wait_until="domcontentloaded",
        )

        self.assert_loaded()

    def open_from_sidebar(self):
        self.navigation_link.click()
        self.assert_loaded()

    def assert_loaded(self):
        expect(self.page).to_have_url(
            re.compile(
                rf"{re.escape(self.PATH)}/?(?:\?.*)?$"
            )
        )

        expect(self.heading).to_be_visible()
        expect(self.saved_forms_tab).to_be_visible()
        expect(self.completed_forms_tab).to_be_visible()
        expect(self.new_form_button).to_be_visible()

        expect(self.forms_table).to_be_visible(
            timeout=30000
        )

    # ==========================================================
    # TABLE SYNCHRONIZATION
    # ==========================================================

    def wait_for_table(self, require_records=False):
        expect(self.forms_table).to_be_visible(
            timeout=30000
        )

        expect(self.loading_spinner).to_have_count(
            0,
            timeout=60000,
        )

        if require_records:
            expect(self.rows.first).to_be_visible(
                timeout=60000
            )
        else:
            expect(
                self.rows.first.or_(
                    self.empty_state
                ).first
            ).to_be_visible(timeout=60000)

        expect(self.loading_spinner).to_have_count(
            0,
            timeout=60000,
        )

    def wait_for_tab_records_change(self, old_ids):
        self.page.wait_for_function(
            """
            oldIds => {
                const main = document.querySelector('main');

                if (!main) {
                    return false;
                }

                const loading = Array.from(
                    main.querySelectorAll(
                        '.ant-spin-spinning'
                    )
                ).some(
                    element =>
                        element.getClientRects().length > 0
                );

                if (loading) {
                    return false;
                }

                const table = Array.from(
                    main.querySelectorAll('table')
                ).find(table =>
                    table.getClientRects().length > 0 &&
                    Array.from(
                        table.querySelectorAll('th')
                    ).some(
                        th =>
                            th.innerText.trim() ===
                            'Property Address'
                    )
                );

                if (!table) {
                    return false;
                }

                const rows = Array.from(
                    table.querySelectorAll(
                        'tbody tr.ant-table-row[data-row-key]'
                    )
                ).filter(
                    row => row.getClientRects().length > 0
                );

                const ids = rows.map(
                    row => row.getAttribute('data-row-key')
                );

                const empty = table.querySelector(
                    'tr.ant-table-placeholder '
                    + '.ant-empty-description'
                );

                if (ids.length === 0) {
                    return oldIds.length > 0 &&
                        empty &&
                        empty.getClientRects().length > 0;
                }

                return JSON.stringify(ids) !==
                    JSON.stringify(oldIds);
            }
            """,
            arg=old_ids,
            timeout=60000,
        )

        self.wait_for_table()

    # ==========================================================
    # SAVED AND COMPLETED FORMS TABS
    # ==========================================================

    def switch_saved_forms(self):
        self.wait_for_table()

        active_class = re.compile(r"\bactive\b")

        classes = (
            self.saved_forms_tab.get_attribute("class")
            or ""
        )

        if not active_class.search(classes):
            old_ids = self.record_ids()

            self.saved_forms_tab.click()

            expect(self.saved_forms_tab).to_have_class(
                active_class
            )

            expect(
                self.completed_forms_tab
            ).not_to_have_class(active_class)

            self.wait_for_tab_records_change(old_ids)

        expect(self.saved_forms_tab).to_have_class(
            active_class
        )

        expect(
            self.completed_forms_tab
        ).not_to_have_class(active_class)

        self.wait_for_table()

    def switch_completed_forms(self):
        self.wait_for_table()

        active_class = re.compile(r"\bactive\b")

        classes = (
            self.completed_forms_tab.get_attribute("class")
            or ""
        )

        if not active_class.search(classes):
            old_ids = self.record_ids()

            self.completed_forms_tab.click()

            expect(
                self.completed_forms_tab
            ).to_have_class(active_class)

            expect(
                self.saved_forms_tab
            ).not_to_have_class(active_class)

            self.wait_for_tab_records_change(old_ids)

        expect(self.completed_forms_tab).to_have_class(
            active_class
        )

        expect(
            self.saved_forms_tab
        ).not_to_have_class(active_class)

        self.wait_for_table()

    # ==========================================================
    # TABLE HEADER VALIDATION
    # ==========================================================

    def assert_headers(self):
        headers = self.forms_table.get_by_role(
            "columnheader"
        )

        expect(headers).to_have_text(
            list(self.HEADERS)
        )

    # ==========================================================
    # TABLE RECORD LOCATORS
    # ==========================================================

    def row(self, index=0):
        return self.rows.nth(index)

    def row_by_id(self, record_id):
        return self.rows.and_(
            self.page.locator(
                f"tr[data-row-key={json.dumps(str(record_id))}]"
            )
        )

    def rows_by_form_type(self, form_type):
        return self.rows.filter(
            has=self.page.locator(
                "td:nth-child(2)",
                has_text=re.compile(
                    rf"^\s*{re.escape(form_type)}\s*$"
                ),
            )
        )

    def record_id(self, row):
        expect(row).to_be_visible()

        value = row.get_attribute("data-row-key")

        assert value, "Form record ID is missing"

        return value

    def record_ids(self):
        return self.rows.evaluate_all(
            """
            rows => rows.map(
                row => row.getAttribute('data-row-key')
            )
            """
        )

    def record_count(self):
        return self.rows.count()

    # ==========================================================
    # TABLE CELL LOCATORS
    # ==========================================================

    def property_address(self, row):
        return row.locator("td").nth(0)

    def form_type(self, row):
        return row.locator("td").nth(1)

    def involved_parties(self, row):
        return row.locator(".involved-party span")

    def signature_icons(self, row):
        return row.locator(".involved-party img")

    def received_signature_icons(self, row):
        return row.locator(
            'img[alt="Signature received"]'
        )

    def created_date(self, row):
        return row.locator("td").nth(3)

    def updated_date(self, row):
        return row.locator("td").nth(4)

    # ==========================================================
    # RECORD SNAPSHOTS
    # ==========================================================

    def record_snapshot(self, row):
        expect(row).to_have_count(1)
        expect(row).to_be_visible()

        expect(row.locator("td")).to_have_count(5)

        snapshot = row.evaluate(
            """
            row => ({
                id: row.getAttribute('data-row-key'),
                cells: Array.from(
                    row.querySelectorAll(':scope > td')
                ).map(
                    cell => cell.innerText.trim()
                )
            })
            """
        )

        assert snapshot["id"], (
            "Form record ID is missing"
        )

        assert len(snapshot["cells"]) == 5, (
            f"Incorrect column count for "
            f"record {snapshot['id']}"
        )

        return snapshot

    # ==========================================================
    # DATE VALIDATION
    # ==========================================================

    @staticmethod
    def parse_date(value):
        normalized = " ".join(value.split())

        return datetime.strptime(
            normalized,
            "%B %d, %Y %I:%M %p",
        )

    def assert_record_dates(self, row, snapshot=None):
        if snapshot is None:
            snapshot = self.record_snapshot(row)

        record_id = snapshot["id"]
        cells = snapshot["cells"]

        address = cells[0]
        created_text = cells[3]
        updated_text = cells[4]

        assert created_text, (
            f"Created Date is empty for "
            f"record {record_id}"
        )

        assert updated_text, (
            f"Last Updated Date is empty for "
            f"record {record_id}"
        )

        try:
            created = self.parse_date(created_text)
            updated = self.parse_date(updated_text)

        except ValueError as error:
            raise AssertionError(
                f"Invalid date format.\n"
                f"Record ID: {record_id}\n"
                f"Property Address: {address}\n"
                f"Created Date: {created_text}\n"
                f"Last Updated Date: {updated_text}"
            ) from error

        assert updated >= created, (
            f"Last Updated Date is earlier "
            f"than Created Date.\n"
            f"Record ID: {record_id}\n"
            f"Property Address: {address}\n"
            f"Created Date: {created_text}\n"
            f"Last Updated Date: {updated_text}\n"
            f"Parsed Created Date: {created!r}\n"
            f"Parsed Last Updated Date: {updated!r}"
        )

    # ==========================================================
    # RECORD VALUE VALIDATION
    # ==========================================================

    def assert_record_values(self, row):
        snapshot = self.record_snapshot(row)

        record_id = snapshot["id"]
        cells = snapshot["cells"]

        address = cells[0]
        form_type = cells[1]

        assert address.strip(), (
            f"Property Address is empty "
            f"for record {record_id}"
        )

        assert form_type.strip() in (
            "Form 6",
            "Form 6A",
        ), (
            f"Invalid form type '{form_type}' "
            f"for record {record_id}"
        )

        self.assert_record_dates(
            row,
            snapshot=snapshot,
        )

    def assert_unique_records(self):
        ids = self.record_ids()

        assert len(ids) == len(set(ids)), (
            f"Duplicate form records detected: {ids}"
        )

    # ==========================================================
    # PAGINATION VALIDATION
    # ==========================================================

    def current_page_number(self):
        expect(self.active_page).to_be_visible()

        return int(
            self.active_page.inner_text().strip()
        )

    def assert_previous_disabled(self):
        expect(self.previous_page).to_have_attribute(
            "aria-disabled",
            "true",
        )

    def assert_next_disabled(self):
        expect(self.next_page).to_have_attribute(
            "aria-disabled",
            "true",
        )

    def wait_for_page_change(self, old_ids):
        self.page.wait_for_function(
            """
            oldIds => {
                const rows = Array.from(
                    document.querySelectorAll(
                        'main tbody '
                        + 'tr.ant-table-row[data-row-key]'
                    )
                ).filter(
                    row => row.getClientRects().length > 0
                );

                const ids = rows.map(
                    row => row.getAttribute('data-row-key')
                );

                return ids.length > 0 &&
                    JSON.stringify(ids) !==
                    JSON.stringify(oldIds);
            }
            """,
            arg=old_ids,
            timeout=60000,
        )

        self.wait_for_table(require_records=True)

    def go_to_page(self, number):
        self.wait_for_table(require_records=True)

        if self.current_page_number() == number:
            return

        old_ids = self.record_ids()

        self.pagination.locator(
            f'li.ant-pagination-item[title="{number}"]'
        ).click()

        expect(self.active_page).to_have_text(
            str(number)
        )

        self.wait_for_page_change(old_ids)

    def go_next(self):
        self.wait_for_table(require_records=True)

        old_ids = self.record_ids()
        old_page = self.current_page_number()

        expect(
            self.next_page.locator("button")
        ).to_be_enabled()

        self.next_page.locator("button").click()

        expect(self.active_page).to_have_text(
            str(old_page + 1)
        )

        self.wait_for_page_change(old_ids)

    def go_previous(self):
        self.wait_for_table(require_records=True)

        old_ids = self.record_ids()
        old_page = self.current_page_number()

        expect(
            self.previous_page.locator("button")
        ).to_be_enabled()

        self.previous_page.locator("button").click()

        expect(self.active_page).to_have_text(
            str(old_page - 1)
        )

        self.wait_for_page_change(old_ids)

    # ==========================================================
    # FORM NAVIGATION
    # ==========================================================

    def open_new_form(self):
        expect(self.new_form_button).to_be_enabled()

        self.new_form_button.click()

        expect(self.back_to_forms).to_be_visible(
            timeout=30000
        )

        expect(
            self.main.locator(".form-header")
        ).to_be_visible(timeout=30000)

    def open_record(self, row):
        expect(row).to_be_visible()

        address_link = row.locator(
            "button.form-address-link"
        )

        expect(address_link).to_be_visible()

        address_link.click()

        expect(self.back_to_forms).to_be_visible(
            timeout=30000
        )

    def return_to_listing(self):
        self.back_to_forms.click()
        self.assert_loaded()
