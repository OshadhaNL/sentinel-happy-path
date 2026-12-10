from config.tenant_loader import tenant_text, tenant_data
import re
import time

from collections import Counter
from datetime import datetime

from openpyxl import load_workbook
from playwright.sync_api import Page, expect

from pages.settings.settingsPage import SettingsPage


class ActivityLogsPage(SettingsPage):

    PATH = tenant_text("/nolimit/app/activity-logs")

    HEADING = "Activity Logs"

    DESCRIPTION = (
        "Records user and system activities "
        "for tracking and audit purposes."
    )

    SEARCH_PLACEHOLDER = (
        "Search by Client ID or Document name"
    )

    EMPTY_MESSAGE = (
        "It looks like you haven't submitted "
        "any documents for scanning yet."
    )

    HEADERS = [
        "Date & Time",
        "Client ID",
        "Activity",
        "Actioned By",
        "Description",
        "Details",
    ]

    PAGE_SIZES = [10, 20, 50, 100]

    TIMEOUT = 30000

    def __init__(self, page: Page, origin: str):

        super().__init__(page, origin)

        # ==============================================
        # Page elements
        # ==============================================

        self.heading = self.main.get_by_role(
            "heading",
            name=self.HEADING,
            exact=True,
        )

        self.description = self.main.get_by_text(
            self.DESCRIPTION,
            exact=True,
        )

        # ==============================================
        # Search
        # ==============================================

        # ==============================================
        # SEARCH LOCATORS
        # ==============================================

        self.search_input = self.main.get_by_placeholder(
            self.SEARCH_PLACEHOLDER,
            exact=True,
        )

        self.search_box = self.main.locator(
            ".search-box-z"
        ).filter(
            has=self.page.get_by_placeholder(
                self.SEARCH_PLACEHOLDER,
                exact=True,
            )
        )

        self.search_button = self.search_box.locator(
            "button.search-btn"
        )

        self.clear_search_button = self.search_box.locator(
            "button.clear-btn"
        )

        # ==============================================
        # User filter
        # ==============================================

        self.user_filter = self.main.locator(
            ".ant-select"
        ).filter(
            has=self.page.locator(
                ".ant-select-selection-placeholder"
            ).filter(
                has_text="Filter by action user"
            )
        )

        # The placeholder disappears after selecting a
        # user. Use the non-pagination select for actions.

        self.user_filter_control = self.main.locator(
            ".ant-select:not("
            ".ant-pagination-options-size-changer)"
        ).filter(visible=True)

        self.user_filter_selector = (
            self.user_filter_control.locator(
                ".ant-select-selector"
            )
        )

        self.user_filter_placeholder = (
            self.user_filter_control.locator(
                ".ant-select-selection-placeholder"
            )
        )

        self.selected_user = (
            self.user_filter_control.locator(
                ".ant-select-selection-item"
            )
        )

        self.clear_user_button = (
            self.user_filter_control.locator(
                ".ant-select-clear"
            )
        )

        self.dropdown = self.page.locator(
            ".ant-select-dropdown:visible"
        )

        self.dropdown_options = self.dropdown.locator(
            ".ant-select-item-option-content"
        )

        # ==============================================
        # Date range
        # ==============================================

        self.date_picker = self.main.locator(
            ".ant-picker-range"
        )

        self.start_date = self.main.get_by_placeholder(
            "Start Date",
            exact=True,
        )

        self.end_date = self.main.get_by_placeholder(
            "End Date",
            exact=True,
        )

        self.calendar_icon = self.date_picker.get_by_role(
            "img",
            name="calendar",
        )

        self.calendar = self.page.locator(
            ".ant-picker-dropdown:visible"
        )

        self.clear_date_button = self.date_picker.locator(
            ".ant-picker-clear"
        )

        # ==============================================
        # Extract
        # ==============================================

        self.extract_button = self.main.locator(
            "button.primary-btn"
        ).filter(
            has_text="Extract"
        )

        # ==============================================
        # TABLE LOCATORS
        # ==============================================

        self.table = self.main.get_by_role(
            "table"
        ).filter(
            has=self.page.get_by_role(
                "columnheader",
                name="Actioned By",
                exact=True,
            )
        )

        self.rows = self.table.locator(
            "tbody tr.ant-table-row[data-row-key]"
        ).filter(visible=True)

        self.table_headers = self.table.locator(
            "thead th"
        )

        self.empty_state = self.main.locator(
            ".empty-table, .ant-empty"
        ).filter(visible=True)

        self.empty_message = self.main.get_by_text(
            self.EMPTY_MESSAGE,
            exact=True,
        )

        self.loading = self.main.locator(
            ".ant-spin-spinning:visible, "
            ".loader-z-icon:visible .fa-spin:visible"
        )

        # ==============================================
        # Pagination
        # ==============================================

        self.pagination = self.main.locator(
            ".ant-pagination:visible"
        )

        self.previous_button = self.pagination.locator(
            ".ant-pagination-prev button"
        )

        self.next_button = self.pagination.locator(
            ".ant-pagination-next button"
        )

        self.active_page = self.pagination.locator(
            ".ant-pagination-item-active"
        )

        self.page_numbers = self.pagination.locator(
            ".ant-pagination-item"
        )

        self.page_size_selector = self.pagination.locator(
            ".ant-pagination-options-size-changer "
            ".ant-select-selector"
        )

        self.selected_page_size = self.pagination.locator(
            ".ant-pagination-options-size-changer "
            ".ant-select-selection-item"
        )

        # ==============================================
        # Details modal
        # ==============================================

        self.details_modal = self.page.locator(
            ".modal-z-card:visible"
        )

        self.modal_body = self.details_modal.locator(
            ".modal-z-body"
        )

        self.modal_description = self.modal_body.locator(
            "p"
        )

        self.modal_details = self.modal_body.locator(
            "ul li"
        )

        self.modal_close = self.details_modal.locator(
            ".modal-z-close"
        )

    # ==================================================
    # Navigation
    # ==================================================

    def open(self, name="Activity Logs"):

        super().open(name)

        self.assert_loaded()

    def open_from_sidebar(self, name="Activity Logs"):

        super().open_from_sidebar(name)

        self.assert_loaded()

    def assert_loaded(self):

        expect(self.page).to_have_url(
            re.compile(
                tenant_text(r".*/nolimit/app/activity-logs/?"
                r"(?:[?#].*)?$")
            ),
            timeout=self.TIMEOUT,
        )

        expect(self.heading).to_be_visible(
            timeout=self.TIMEOUT
        )

        expect(self.description).to_be_visible(
            timeout=self.TIMEOUT
        )

        expect(self.search_input).to_be_visible(
            timeout=self.TIMEOUT
        )

    def wait_for_table(self):

        expect(
            self.loading
        ).to_have_count(
            0,
            timeout=self.TIMEOUT,
        )

        expect(
            self.rows.first
            .or_(self.empty_state.first)
            .or_(self.empty_message)
            .first
        ).to_be_visible(
            timeout=self.TIMEOUT,
        )

    def require_records(self):

        self.wait_for_table()

        expect(
            self.table
        ).to_be_visible(
            timeout=self.TIMEOUT,
        )

        expect(
            self.rows.first
        ).to_be_visible(
            timeout=self.TIMEOUT,
        )

        print(
            f"Activity Logs table loaded successfully. "
            f"Visible records: {self.rows.count()}"
        )

    # ==================================================
    # Table data
    # ==================================================

    def headers(self):

        expect(self.table).to_be_visible(
            timeout=self.TIMEOUT
        )

        return [
            text.strip()
            for text in self.table_headers.all_text_contents()
            if text.strip()
        ]

    def assert_headers(self):

        actual = self.headers()

        assert actual == self.HEADERS, (
            f"Expected headers: {self.HEADERS}\n"
            f"Actual headers: {actual}"
        )

    def row_count(self):

        return self.rows.count()

    def row_ids(self):

        return self.rows.evaluate_all(
            """
            rows => rows.map(
                row => row.getAttribute('data-row-key')
            )
            """
        )

    def row_values(self, row):

        cells = row.locator("td")

        values = cells.all_inner_texts()

        return self._parse_row_values(values)

    def _parse_row_values(self, values):

        # Support the observed leading empty column
        # as well as a six-column table.

        if len(values) == 7:
            values = values[1:]

        assert len(values) == 6, (
            f"Unexpected table cell count: {len(values)}"
        )

        return {
            "date_time": self.normalize_text(values[0]),
            "client_id": self.normalize_text(values[1]),
            "activity": self.normalize_text(values[2]),
            "actioned_by": self.normalize_text(values[3]),
            "description": self.normalize_text(values[4]),
        }

    def records(self):

        # Read all cells atomically rather than resolving live nth locators
        # individually while React replaces the filtered table rows.
        previous = None
        deadline = time.monotonic() + self.TIMEOUT / 1000
        while time.monotonic() < deadline:
            if self.loading.count():
                previous = None
            else:
                snapshot = self.rows.evaluate_all(
                    """rows => rows.map(row => ({
                        key: row.getAttribute('data-row-key'),
                        values: Array.from(row.cells, cell => cell.innerText)
                    }))"""
                )
                if not self.loading.count() and (
                    snapshot or self.empty_state.is_visible()
                    or self.empty_message.is_visible()
                ):
                    if snapshot == previous:
                        return [self._parse_row_values(row["values"])
                                for row in snapshot]
                    previous = snapshot
                else:
                    previous = None
            self.page.wait_for_timeout(250)
        raise AssertionError("Activity Logs table did not stabilize.")

    def assert_client_id_and_date_results(self, client_id, start, end):

        def matching_records():
            records = self.records()
            return bool(records) and all(
                client_id.casefold() in record["client_id"].casefold()
                and start <= self.parse_datetime(record["date_time"]).date() <= end
                for record in records
            )

        self.wait_until(
            matching_records,
            f"Activity Logs did not match both Client ID {client_id} "
            f"and date range {start} to {end}.",
        )

    @staticmethod
    def normalize_text(value):

        if value is None:
            return ""

        return " ".join(str(value).split())

    def assert_empty(self):

        expect(self.empty_state).to_be_visible(
            timeout=self.TIMEOUT
        )

        expect(self.rows).to_have_count(
            0,
            timeout=self.TIMEOUT,
        )

    def parse_datetime(self, value):

        if isinstance(value, datetime):

            return value.replace(
                second=0,
                microsecond=0,
            )

        value = self.normalize_text(value)

        formats = [
            "%B %d, %Y %I:%M %p",
            "%b %d, %Y %I:%M %p",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%dT%H:%M:%S",
        ]

        for date_format in formats:

            try:

                return datetime.strptime(
                    value,
                    date_format,
                ).replace(
                    second=0,
                    microsecond=0,
                )

            except ValueError:

                continue

        raise AssertionError(
            f"Unsupported Activity Logs date format: {value}"
        )

    def assert_descending_dates(self):

        dates = [
            self.parse_datetime(record["date_time"])
            for record in self.records()
        ]

        assert dates == sorted(
            dates,
            reverse=True,
        ), "Activity logs are not in descending date order."

    def wait_until(self, predicate, message, timeout=None):

        timeout = timeout or self.TIMEOUT

        deadline = time.monotonic() + timeout / 1000

        while time.monotonic() < deadline:

            if predicate():
                return

            self.page.wait_for_timeout(250)

        raise AssertionError(message)

    def wait_for_rows_to_change(self, previous_ids):

        self.wait_until(
            lambda: (
                self.row_ids() != previous_ids
                and (
                    self.row_count() > 0
                    or self.empty_state.is_visible()
                )
            ),
            "Activity Logs records did not change.",
        )

        self.wait_for_table()

    # ==================================================
    # Search
    # ==================================================

    def search(self, value, submit="click"):

        expect(
            self.search_input
        ).to_be_visible(
            timeout=self.TIMEOUT
        )

        self.search_input.fill(value)

        expect(
            self.search_input
        ).to_have_value(value)

        if submit == "click":

            expect(
                self.search_button
            ).to_be_visible()

            expect(
                self.search_button
            ).to_be_enabled()

            self.search_button.click()

        elif submit == "enter":

            self.search_input.press("Enter")

        else:

            raise ValueError(
                f"Unsupported search method: {submit}"
            )

        self.wait_for_table()

        print(f"Activity Logs search submitted: {value}")

    def clear_search(self):

        if self.search_input.input_value():
            expect(
                self.clear_search_button
            ).to_be_visible()

            self.clear_search_button.click()

        expect(
            self.search_input
        ).to_have_value("")

        self.wait_for_table()

        print("Activity Logs search cleared.")

    def assert_client_id_results(self, client_id):

        def matching_records():

            records = self.records()

            return bool(records) and all(
                client_id.casefold()
                in record["client_id"].casefold()
                for record in records
            )

        self.wait_until(
            matching_records,
            f"Search did not return matching Client IDs: "
            f"{client_id}",
        )

        print(
            f"Client ID search returned "
            f"{self.row_count()} records."
        )

    def find_existing_client_id(self, max_pages=10):

        self.require_records()

        for index in range(max_pages):

            for record in self.records():

                client_id = record["client_id"]

                if client_id.upper() not in {
                    "",
                    "N/A",
                    "-",
                    "NONE",
                    "NULL",
                }:

                    return client_id

            if (
                index == max_pages - 1
                or self.next_button.is_disabled()
            ):

                break

            self.go_next()

        return None

    # ==================================================
    # User filter
    # ==================================================

    def open_user_filter(self):

        expect(
            self.user_filter_selector
        ).to_be_visible()

        self.user_filter_selector.click()

        expect(self.dropdown).to_be_visible(
            timeout=self.TIMEOUT
        )

    def user_options(self):

        self.open_user_filter()

        expect(
            self.dropdown_options.first
        ).to_be_visible(timeout=self.TIMEOUT)

        options = [
            text.strip()
            for text in self.dropdown_options.all_text_contents()
            if text.strip()
        ]

        self.heading.click()

        expect(self.dropdown).to_have_count(0)

        return list(dict.fromkeys(options))

    def select_user(self, username):

        self.open_user_filter()

        option = self.dropdown.get_by_text(
            username,
            exact=True,
        )

        expect(option).to_be_visible(
            timeout=self.TIMEOUT
        )

        option.click()

        expect(self.selected_user).to_have_text(
            username,
            timeout=self.TIMEOUT,
        )

        print(f"Selected activity user: {username}")

    def assert_user_results(self, username):

        def matching_records():

            records = self.records()

            return bool(records) and all(
                record["actioned_by"] == username
                for record in records
            )

        self.wait_until(
            matching_records,
            f"Activity records do not match user: "
            f"{username}",
        )

    def clear_user_filter(self):

        self.user_filter_control.hover()

        expect(
            self.clear_user_button
        ).to_be_visible(timeout=self.TIMEOUT)

        self.clear_user_button.click()

        expect(
            self.user_filter_placeholder
        ).to_have_text("Filter by action user")

    # ==================================================
    # Date range
    # ==================================================

    def open_calendar(self):

        self.start_date.click()

        expect(self.calendar).to_be_visible(
            timeout=self.TIMEOUT
        )

    def close_calendar(self):

        self.heading.click()

        expect(self.calendar).to_have_count(0)

    def set_date_range(self, start, end):

        assert start <= end

        # Ant Design's usual date format.
        # Can be adjusted after the first live run.

        start_text = start.strftime("%Y-%m-%d")
        end_text = end.strftime("%Y-%m-%d")

        expect(self.start_date).to_be_editable()
        expect(self.end_date).to_be_editable()

        self.start_date.click()
        self.start_date.fill(start_text)
        self.start_date.press("Tab")

        self.end_date.click()
        self.end_date.fill(end_text)
        self.end_date.press("Enter")

        self.heading.click()

        expect(self.start_date).to_have_value(
            start_text,
            timeout=self.TIMEOUT,
        )

        expect(self.end_date).to_have_value(
            end_text,
            timeout=self.TIMEOUT,
        )

        print(
            f"Activity Logs date range: "
            f"{start_text} to {end_text}"
        )

    def assert_date_results(self, start, end):

        def matching_records():

            records = self.records()

            return bool(records) and all(
                start <= self.parse_datetime(
                    record["date_time"]
                ).date() <= end
                for record in records
            )

        self.wait_until(
            matching_records,
            f"Activity records are outside the date range "
            f"{start} to {end}.",
        )

    def clear_date_range(self):

        self.date_picker.hover()

        expect(
            self.clear_date_button
        ).to_be_visible(timeout=self.TIMEOUT)

        self.clear_date_button.click()

        expect(self.start_date).to_have_value("")
        expect(self.end_date).to_have_value("")

    # ==================================================
    # Pagination
    # ==================================================

    def current_page(self):

        expect(self.active_page).to_be_visible(
            timeout=self.TIMEOUT
        )

        return int(
            self.active_page.get_attribute("title")
        )

    def last_page(self):

        values = [
            int(value)
            for value in self.page_numbers.evaluate_all(
                """
                items => items.map(
                    item => item.getAttribute('title')
                )
                """
            )
            if value and value.isdigit()
        ]

        assert values, "No pagination page numbers found."

        return max(values)

    def current_page_size(self):

        expect(
            self.selected_page_size
        ).to_be_visible()

        text = self.selected_page_size.inner_text()

        return int(text.split("/")[0].strip())

    def go_next(self):

        previous_ids = self.row_ids()

        expected_page = self.current_page() + 1

        expect(self.next_button).to_be_enabled()

        self.next_button.click()

        expect(self.active_page).to_have_attribute(
            "title",
            str(expected_page),
            timeout=self.TIMEOUT,
        )

        self.wait_for_rows_to_change(previous_ids)

        print(f"Activity Logs page: {expected_page}")

    def go_previous(self):

        previous_ids = self.row_ids()

        expected_page = self.current_page() - 1

        expect(self.previous_button).to_be_enabled()

        self.previous_button.click()

        expect(self.active_page).to_have_attribute(
            "title",
            str(expected_page),
            timeout=self.TIMEOUT,
        )

        self.wait_for_rows_to_change(previous_ids)

    def go_to_page(self, number):

        if self.current_page() == number:
            return

        previous_ids = self.row_ids()

        target = self.pagination.locator(
            f'.ant-pagination-item[title="{number}"]'
        )

        expect(target).to_be_visible()

        target.click()

        expect(self.active_page).to_have_attribute(
            "title",
            str(number),
            timeout=self.TIMEOUT,
        )

        self.wait_for_rows_to_change(previous_ids)

    def page_size_options(self):

        self.page_size_selector.click()

        expect(self.dropdown).to_be_visible()

        expect(
            self.dropdown_options.first
        ).to_be_visible()

        options = [
            int(text.split("/")[0].strip())
            for text in self.dropdown_options.all_text_contents()
        ]

        self.heading.click()

        expect(self.dropdown).to_have_count(0)

        return options

    def change_page_size(self, size):

        assert size in self.PAGE_SIZES

        self.page_size_selector.click()

        option = self.dropdown.get_by_text(
            f"{size} / page",
            exact=True,
        )

        expect(option).to_be_visible()

        option.click()

        expect(
            self.selected_page_size
        ).to_have_text(
            f"{size} / page",
            timeout=self.TIMEOUT,
        )

        self.wait_for_table()

        if self.last_page() > 1:

            expect(self.rows).to_have_count(
                size,
                timeout=self.TIMEOUT,
            )

        else:

            assert self.row_count() <= size

        print(
            f"Page size: {size}; "
            f"Displayed rows: {self.row_count()}"
        )

    # ==================================================
    # Details modal
    # ==================================================

    def open_details(self, row):

        button = row.locator("button.action-btn")

        expect(button).to_be_visible()
        expect(button).to_be_enabled()

        button.click()

        expect(self.details_modal).to_be_visible(
            timeout=self.TIMEOUT
        )

        expect(
            self.modal_body.get_by_text(
                "Description",
                exact=True,
            )
        ).to_be_visible()

        expect(
            self.modal_body.get_by_text(
                "Details",
                exact=True,
            )
        ).to_be_visible()

    def details_text(self):

        return [
            self.normalize_text(value)
            for value in self.modal_details.all_inner_texts()
        ]

    def close_details(self):

        expect(self.modal_close).to_be_visible()

        self.modal_close.click()

        expect(self.details_modal).to_have_count(
            0,
            timeout=self.TIMEOUT,
        )

    # ==================================================
    # Excel export
    # ==================================================

    def download_excel(self, destination):

        expect(self.extract_button).to_be_enabled()

        with self.page.expect_download(
            timeout=60000
        ) as download_info:

            self.extract_button.click()

        download = download_info.value

        assert download.failure() is None

        filename = download.suggested_filename

        assert filename.lower().endswith(".xlsx"), (
            f"Unexpected export format: {filename}"
        )

        destination.mkdir(
            parents=True,
            exist_ok=True,
        )

        path = destination / filename

        download.save_as(str(path))

        assert path.exists()

        assert path.stat().st_size > 0

        print(
            f"Downloaded Excel: {path.name} "
            f"({path.stat().st_size} bytes)"
        )

        return path

    def read_excel(self, path):

        workbook = load_workbook(
            path,
            read_only=True,
            data_only=True,
        )

        try:

            worksheet = workbook.active

            values = list(
                worksheet.iter_rows(values_only=True)
            )

            assert values, (
                "Downloaded workbook is empty."
            )

            headers = [
                self.normalize_text(value)
                for value in values[0]
            ]

            records = [
                row
                for row in values[1:]
                if any(
                    value is not None
                    for value in row
                )
            ]

            print(
                f"Excel worksheet: {worksheet.title}; "
                f"Records: {len(records)}"
            )

            return {
                "sheet_name": worksheet.title,
                "headers": headers,
                "records": records,
            }

        finally:

            workbook.close()

    def normalize_client_id(self, value):

        value = self.normalize_text(value)

        if value.upper() in {
            "",
            "N/A",
            "NONE",
            "NULL",
        }:

            return ""

        return value

    def ui_record_key(self, record):

        return (
            self.parse_datetime(record["date_time"]),
            self.normalize_client_id(record["client_id"]),
            self.normalize_text(record["activity"]),
            self.normalize_text(record["actioned_by"]),
            self.normalize_text(record["description"]),
        )

    def excel_record_key(self, record):

        assert len(record) >= 6

        return (
            self.parse_datetime(record[0]),
            self.normalize_client_id(record[1]),
            self.normalize_text(record[2]),
            self.normalize_text(record[3]),
            self.normalize_text(record[4]),
        )

    def assert_excel_matches_records(
        self,
        excel,
        expected_records,
    ):

        assert excel["headers"] == self.HEADERS, (
            f"Unexpected Excel headers: "
            f"{excel['headers']}"
        )

        assert len(excel["records"]) == len(
            expected_records
        ), (
            f"Expected {len(expected_records)} records, "
            f"exported {len(excel['records'])} records."
        )

        expected = Counter(
            self.ui_record_key(record)
            for record in expected_records
        )

        actual = Counter(
            self.excel_record_key(record)
            for record in excel["records"]
        )

        assert actual == expected, (
            "Exported records do not match "
            "the displayed Activity Logs.\n"
            f"Missing records: {expected - actual}\n"
            f"Unexpected records: {actual - expected}"
        )

        print(
            "Excel records successfully matched "
            "the displayed table."
        )