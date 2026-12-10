from config.tenant_loader import tenant_text, tenant_data

import re
from datetime import date, timedelta
from pathlib import Path

from playwright.sync_api import (
    Page,
    expect,
    TimeoutError as PlaywrightTimeoutError,
)

from pages.sidebarPage import SidebarPage


class ProfilesPage:

    HEADERS = [
        "Client ID",
        "Name",
        "Type",
        "Status",
        "Onboarded Date",
        "Risk Rating",
        "Onboarded By",
    ]

    def __init__(self, page: Page):
        self.page = page

        # Page information
        self.heading = page.get_by_role(
            "heading", name="Profiles", exact=True
        )
        self.description = page.get_by_text(
            "View and manage profiles of existing clients.",
            exact=True
        )

        # Search
        self.search_input = page.get_by_placeholder(
            "Search by client ID or name"
        )
        self.search_button = page.locator("button.search-btn")
        self.search_icon = self.search_button.locator(
            "i.fa-search"
        )
        self.clear_button = page.locator("button.clear-btn")

        # Date picker
        self.date_picker = page.locator(".ant-picker-range")
        self.start_date = page.get_by_placeholder("Start Date")
        self.end_date = page.get_by_placeholder("End Date")
        self.calendar_icon = self.date_picker.locator(
            ".anticon-calendar"
        )

        # Extract
        self.extract_button = page.locator(
            "button.primary-btn"
        ).filter(has_text="Extract")
        self.extract_icon = self.extract_button.locator(
            "i.fa-arrow-to-bottom"
        )

        # My Files / All Files
        self.my_files_tab = page.locator(
            ".tab-z-option"
        ).filter(has_text="My Files")

        self.all_files_tab = page.locator(
            ".tab-z-option"
        ).filter(has_text="All Files")

        self.my_files_icon = self.my_files_tab.locator(
            "i.fa-folder"
        )
        self.all_files_icon = self.all_files_tab.locator(
            "i.fa-folders"
        )

        # Profiles table
        self.table_wrapper = page.locator(
            ".table-scroll-wrapper .ant-table-wrapper"
        )
        self.table = self.table_wrapper.locator(
            ".ant-table"
        )
        self.headers = self.table.locator(
            "thead.ant-table-thead th"
        )
        self.rows = self.table.locator(
            "tbody.ant-table-tbody tr.ant-table-row"
        )
        # Ant Design pagination can be rendered outside the table wrapper.
        self.pagination = page.locator("ul.ant-pagination:visible").first

    # ==========================================
    # Navigation
    # ==========================================

    def open_profiles(self):
        sidebar = SidebarPage(self.page)
        sidebar.navigate_to("Profiles")
        sidebar.assert_page_heading("Profiles")
        self.wait_for_table()

    def verify_heading(self):
        expect(self.heading).to_be_visible()

    def verify_description(self):
        expect(self.description).to_be_visible()

    # ==========================================
    # Search
    # ==========================================

    def verify_search_input(self):
        expect(self.search_input).to_be_visible()

    def verify_search_icon(self):
        expect(self.search_icon).to_be_visible()

    def verify_search_placeholder(self):
        expect(self.search_input).to_have_attribute(
            "placeholder",
            "Search by client ID or name"
        )

    def enter_search_text(self, text):
        self.search_input.fill(text)
        expect(self.search_input).to_have_value(text)

    def perform_search(self, text):
        self.search_input.fill(text)
        self.search_button.click()

        expect(self.search_input).to_have_value(text)

    def verify_search_results(self, column_index, search_text):
        expected = search_text.casefold()

        self.page.wait_for_function(
            """
            ({columnIndex, searchText}) => {
                const rows = Array.from(
                    document.querySelectorAll(
                        ".table-scroll-wrapper " +
                        "tbody.ant-table-tbody tr.ant-table-row"
                    )
                );

                if (!rows.length) return false;

                return rows.every(row => {
                    const cells = row.querySelectorAll("td");
                    const value = (
                        cells[columnIndex]?.innerText || ""
                    ).trim().toLowerCase();

                    return value.includes(searchText);
                });
            }
            """,
            arg={
                "columnIndex": column_index,
                "searchText": expected,
            },
            timeout=20000,
        )

        records = self.get_current_page_records()

        field = (
            "client_id"
            if column_index == 0
            else "name"
        )

        assert records, "No search results found"

        for record in records:
            assert expected in record[field].casefold(), (
                f"Search result mismatch: {record[field]}"
            )

    # ==========================================
    # Date picker
    # ==========================================

    def verify_date_picker(self):
        expect(self.date_picker).to_be_visible()
        expect(self.start_date).to_be_visible()
        expect(self.end_date).to_be_visible()

    def verify_date_placeholders(self):
        expect(self.start_date).to_have_attribute(
            "placeholder", "Start Date"
        )
        expect(self.end_date).to_have_attribute(
            "placeholder", "End Date"
        )

    def verify_calendar_icon(self):
        expect(self.calendar_icon).to_be_visible()

    def select_date_range(self):
        today = date.today()
        start = today.replace(day=1)
        end = min(
            today,
            start + timedelta(days=6)
        )

        self.start_date.click()

        popup = self.page.locator(
            ".ant-picker-dropdown:visible"
        )
        expect(popup).to_be_visible(timeout=10000)

        for selected_date in (start, end):
            value = selected_date.strftime("%Y-%m-%d")

            cell = popup.locator(
                f'td.ant-picker-cell-in-view[title="{value}"]'
            ).first

            expect(cell).to_be_visible(timeout=10000)
            cell.click()

        expect(self.start_date).not_to_have_value("")
        expect(self.end_date).not_to_have_value("")

        return (
            self.start_date.input_value(),
            self.end_date.input_value()
        )

    # ==========================================
    # Extract / Excel download
    # ==========================================

    def verify_extract_button(self):
        expect(self.extract_button).to_be_visible()

    def verify_extract_icon(self):
        expect(self.extract_icon).to_be_visible()

    def download_profiles_excel(self, directory):
        """
        Click Extract and save the actual browser download.

        Waits for table records before exporting and retries
        once if the application does not start a download.
        """

        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)

        # Preserve the caller-selected tab and page for a truthful export check.
        expect(self.table).to_be_visible(timeout=20000)
        expect(self.rows.first).to_be_visible(timeout=20000)
        expect(self.extract_button).to_be_visible(timeout=20000)
        expect(self.extract_button).to_be_enabled(timeout=20000)

        last_error = None

        for attempt in range(1, 3):
            print(f"Excel export attempt {attempt}")

            try:
                with self.page.expect_download(
                    timeout=20000
                ) as download_info:
                    self.extract_button.click()

                download = download_info.value

                filename = download.suggested_filename

                assert re.fullmatch(
                    r"profiles_(?:my-files|all-files)_\d{8}_\d{4}\.xlsx",
                    filename,
                    re.IGNORECASE
                ), (
                    f"Unexpected downloaded filename: {filename}"
                )

                saved_path = directory / filename
                download.save_as(str(saved_path))

                failure = download.failure()
                assert failure is None, (
                    f"Browser download failed: {failure}"
                )

                assert saved_path.exists(), (
                    "Downloaded file does not exist"
                )
                assert saved_path.stat().st_size > 0, (
                    "Downloaded Excel file is empty"
                )

                print(f"Downloaded: {saved_path}")

                return saved_path

            except PlaywrightTimeoutError as error:
                last_error = error
                print(
                    f"No download detected on attempt {attempt}"
                )

                # Collect application error messages.
                notifications = self.page.locator(
                    ".ant-notification-notice, "
                    ".ant-message-notice, "
                    "[role='alert']"
                )

                for index in range(notifications.count()):
                    message = notifications.nth(
                        index
                    ).inner_text().strip()

                    if message:
                        print(
                            f"Application notification: {message}"
                        )

                if attempt == 1:
                    self.page.reload(
                        wait_until="domcontentloaded",
                        timeout=60000
                    )

                    expect(self.heading).to_be_visible(
                        timeout=20000
                    )

                    expect(self.rows.first).to_be_visible(
                        timeout=20000
                    )

        raise AssertionError(
            "Extract was clicked twice, but the browser "
            "did not receive an Excel download. "
            "The export request or application behavior "
            "needs further investigation."
        ) from last_error

    # ==========================================
    # Tabs
    # ==========================================

    def select_my_files(self):
        """
        Switch to My Files and reset pagination.
        """

        self.my_files_tab.click()

        expect(self.my_files_tab).to_have_class(
            re.compile(r"\bactive\b"),
            timeout=20000,
        )

        self.wait_for_table()
        self.go_to_first_page()

        print("Switched to My Files")

    def select_all_files(self):
        """
        Switch to All Files and reset pagination.
        """

        self.all_files_tab.click()

        expect(self.all_files_tab).to_have_class(
            re.compile(r"\bactive\b"),
            timeout=20000,
        )

        self.wait_for_table()
        self.go_to_first_page()
        self.wait_for_profile_records()

        print("Switched to All Files")

    def verify_my_files_icon(self):
        expect(self.my_files_icon).to_be_visible()

    def verify_all_files_icon(self):
        expect(self.all_files_icon).to_be_visible()

    # ==========================================
    # Table
    # ==========================================

    def verify_table_visible(self):
        expect(self.table).to_be_visible()

    def verify_header(self, position, expected):
        expect(
            self.headers.nth(position - 1)
        ).to_have_text(expected)

    def get_first_row_cells(self):
        from config.tenant_loader import active
        if active():
            self.wait_for_table()
            expect(self.rows.first.or_(self.table.locator('.ant-empty').first)).to_be_visible(timeout=20000)
            if not self.rows.count() and self.table.locator('.ant-empty').first.is_visible():
                import pytest
                pytest.skip("BLOCKED: no profiles in current tenant")
        expect(self.rows.first).to_be_visible(
            timeout=20000
        )

        return [
            cell.inner_text().strip()
            for cell in self.rows.first.locator(
                "td"
            ).all()
        ]

    def get_first_row_value(self, column_index):
        return self.get_first_row_cells()[column_index]

    def normalize_onboarded_by(self, text):
        """
        Remove avatar initials from Onboarded By text.

        Example:
            OW Oshadha Weerakon
            -> Oshadha Weerakon
        """
        text = " ".join(text.split())

        parts = text.split(" ", 1)

        if (
            len(parts) == 2
            and re.fullmatch(r"[A-Z]{1,3}", parts[0])
        ):
            return parts[1].strip()

        return text

    def get_current_page_records(self, allow_empty=False):
        expect(self.table).to_be_visible()

        if not allow_empty:
            expect(self.rows.first).to_be_visible(
                timeout=20000
            )

        # Read a complete DOM snapshot before the table can refresh.
        row_cells = self.rows.evaluate_all(
            """rows => rows.map(row => Array.from(
                row.cells, cell => cell.innerText.trim()
            )).filter(cells => cells.length >= 7)"""
        )
        return [
            {
                "client_id": cells[0],
                "name": cells[1],
                "type": cells[2],
                "status": cells[3],
                "onboarded_date": cells[4],
                "risk_rating": cells[5],
                "onboarded_by": self.normalize_onboarded_by(cells[6]),
            }
            for cells in row_cells
        ]

    def get_all_records(self):
        """
        Collect records from every pagination page.

        Wait for both the active page number and table
        records to update before collecting the next page.
        """

        records = []
        visited_pages = set()

        expect(self.table).to_be_visible(timeout=20000)

        self.go_to_first_page()
        while True:
            # Wait until the table is ready.
            expect(self.rows.first).to_be_visible(timeout=20000)

            if self.pagination.count() == 0:
                active_page = "1"
            else:
                active_page = self.pagination.locator(
                    ".ant-pagination-item-active"
                ).inner_text().strip()

            assert active_page not in visited_pages, (
                f"Pagination repeated page {active_page}"
            )

            visited_pages.add(active_page)

            # Read the current page.
            page_records = self.get_current_page_records()

            assert page_records, (
                f"No records found on page {active_page}"
            )

            records.extend(page_records)

            print(
                f"Profiles page {active_page}: "
                f"{len(page_records)} records"
            )

            # Stop if pagination is absent.
            if self.pagination.count() == 0:
                break

            next_button = self.pagination.locator(
                ".ant-pagination-next"
            )

            disabled = (
                    next_button.get_attribute("aria-disabled") == "true"
                    or "ant-pagination-disabled" in (
                            next_button.get_attribute("class") or ""
                    )
            )

            if disabled:
                break

            # Capture current Client IDs before navigating.
            previous_ids = [
                record["client_id"]
                for record in page_records
            ]

            previous_page = active_page

            # Click Next.
            next_button.click()

            # Wait for page number to change.
            expect(
                self.pagination.locator(
                    ".ant-pagination-item-active"
                )
            ).not_to_have_text(
                previous_page,
                timeout=20000
            )

            # IMPORTANT: Wait for table records to change.
            self.page.wait_for_function(
                """
                (previousIds) => {
                    const rows = Array.from(
                        document.querySelectorAll(
                            ".table-scroll-wrapper "
                            + "tbody.ant-table-tbody "
                            + "tr.ant-table-row"
                        )
                    );

                    if (rows.length === 0) {
                        return false;
                    }

                    const currentIds = rows.map(row => {
                        const firstCell = row.querySelector(
                            "td:first-child"
                        );

                        return firstCell
                            ? firstCell.innerText.trim()
                            : "";
                    });

                    return JSON.stringify(currentIds)
                        !== JSON.stringify(previousIds);
                }
                """,
                arg=previous_ids,
                timeout=20000
            )

        # Validate Client IDs after collecting all pages.
        client_ids = [
            record["client_id"]
            for record in records
        ]

        assert len(client_ids) == len(set(client_ids)), (
            "Duplicate Client IDs found across Profiles pages"
        )

        print(
            f"Total Profiles records: {len(records)}"
        )

        return records

    def debug_pagination(self):
        """Print pagination DOM and visible row details for diagnosis."""
        print("\n=== Profiles pagination diagnostics ===")
        print("Visible table rows:", self.rows.count())
        print("Pagination elements inside wrapper:", self.pagination.count())
        print("All Ant Design pagination elements:", self.page.locator("ul.ant-pagination").count())
        print("Next controls:", self.page.locator(".ant-pagination-next").count())
        for index, locator in enumerate(self.page.locator("ul.ant-pagination").all()):
            print(f"Pagination HTML [{index}]:", locator.evaluate("el => el.outerHTML"))
        if self.pagination.count():
            print("Active page:", self.pagination.locator(".ant-pagination-item-active").all_inner_texts())
        print("Current page IDs:", [r["client_id"] for r in self.get_current_page_records(allow_empty=True)])

    # ==========================================
    # Client ID navigation
    # ==========================================

    def click_first_client_id(self):
        expect(self.rows.first).to_be_visible(
            timeout=20000
        )

        link = self.rows.first.locator(
            "td"
        ).first.locator("a")

        expect(link).to_be_visible()

        client_id = link.inner_text().strip()
        link.click()

        return client_id

    def verify_verification_navigation(self, client_id):
        expect(self.page).to_have_url(
            re.compile(
                tenant_text(r"/nolimit/app/profiles/"
                r"(individual|entity)/process"
                r"\?step=verification&client=")
                + re.escape(client_id)
                + r"(?:&.*)?$"
            ),
            timeout=20000
        )


    # Additional listing-page helpers (Phase 1)
    def clear_search(self):
        expect(self.clear_button).to_be_visible()
        self.clear_button.click()
        expect(self.search_input).to_have_value("")

    def current_client_ids(self):
        return [r["client_id"] for r in self.get_current_page_records(allow_empty=True)]

    def assert_rows_match_search(self, query):
        records = self.get_current_page_records(allow_empty=True)
        for record in records:
            assert query.casefold() in record["client_id"].casefold() or query.casefold() in record["name"].casefold(), record
        return records

    def wait_for_search_to_settle(self):
        self.wait_for_table()

    def wait_for_empty_search_results(self, timeout=20000):
        """
        Wait for a search with no matching profiles
        to display an empty table.
        """

        expect(self.table).to_be_visible(timeout=timeout)

        expect(self.rows).to_have_count(
            0,
            timeout=timeout
        )

        self.wait_for_table()

        expect(self.rows).to_have_count(0)

        empty_state = self.table_wrapper.locator(
            ".ant-table-placeholder"
        )

        expect(empty_state).to_be_visible(
            timeout=timeout
        )

    def verify_table_row_integrity(self):
        from datetime import datetime
        for record in self.get_current_page_records(allow_empty=True):
            assert re.fullmatch(r'SENTINEL[A-Z0-9]+', record['client_id']), record
            assert record['name'], record
            assert record['type'].casefold() in ('individual', 'entity'), record
            assert record['status'], record
            datetime.strptime(record['onboarded_date'], '%d-%m-%Y')
            assert record['risk_rating'].casefold() in ('low', 'medium', 'high'), record
            assert record['onboarded_by'], record

    def get_profile_link_info(self, index=0):
        row = self.rows.nth(index)
        expect(row).to_be_visible()
        link = row.locator('td').first.locator('a.table-link')
        return row.locator('td').nth(2).inner_text().strip().lower(), link.inner_text().strip(), link.get_attribute('href')

    def go_to_first_page(self):
        """
        Navigate to page 1 and wait for pagination to update.
        """

        if self.pagination.count() == 0:
            return

        active_page = self.pagination.locator(
            ".ant-pagination-item-active"
        )

        current_page = active_page.inner_text().strip()

        print(f"Current page before reset: {current_page}")

        if current_page == "1":
            return

        first_page = self.pagination.locator(
            ".ant-pagination-item-1"
        )

        expect(first_page).to_be_visible(timeout=10000)

        first_page.click()

        expect(active_page).to_have_text(
            "1",
            timeout=20000,
        )

        self.wait_for_table()

        print(
            "Current page after reset:",
            active_page.inner_text().strip(),
        )

    def wait_for_table(self):
        """
        Wait until the Profiles table is visible
        and any active loading spinner disappears.
        """
        expect(self.table).to_be_visible(timeout=20000)

        spinner = self.table_wrapper.locator(".ant-spin-spinning")

        expect(spinner).to_have_count(
            0,
            timeout=20000,
        )

    # Extended regression helpers: deterministic waits, dates, pagination.
    def wait_for_profile_records(self, timeout=20000):
        expect(self.table).to_be_visible(timeout=timeout)
        expect(self.rows.first).to_be_visible(timeout=timeout)
        expect(self.rows.first.locator("td").first).to_contain_text(
            re.compile(r"SENTINEL[A-Z0-9]+"), timeout=timeout
        )

    def active_page_number(self):
        if self.pagination.count() == 0:
            return 1
        return int(self.pagination.locator('.ant-pagination-item-active').inner_text().strip())

    def pagination_control(self, direction):
        assert direction in ('next', 'prev')
        return self.pagination.locator(f'.ant-pagination-{direction}')

    def pagination_disabled(self, direction):
        if self.pagination.count() == 0:
            return True
        control = self.pagination_control(direction)
        return (control.get_attribute('aria-disabled') == 'true'
                or 'ant-pagination-disabled' in (control.get_attribute('class') or ''))

    def navigate_page(self, direction):
        assert not self.pagination_disabled(direction), f'{direction} is disabled'
        old_page = self.active_page_number()
        old_ids = self.current_client_ids()
        self.pagination_control(direction).click()
        expect(self.pagination.locator('.ant-pagination-item-active')).not_to_have_text(
            str(old_page), timeout=20000)
        # Pagination can update before the request has rendered the next rows.
        try:
            self.page.wait_for_function(
                """previous => {
                    const wrapper = document.querySelector('.table-scroll-wrapper .ant-table-wrapper');
                    if (!wrapper || wrapper.querySelector('.ant-spin-spinning')) return false;
                    const ids = Array.from(wrapper.querySelectorAll(
                        'tbody tr.ant-table-row td:first-child'
                    ), cell => cell.innerText.trim()).filter(Boolean);
                    return ids.length > 0 && (
                        ids.length !== previous.length || ids.some((id, index) => id !== previous[index])
                    );
                }""",
                arg=old_ids,
                timeout=20000,
            )
        except PlaywrightTimeoutError as error:
            raise AssertionError(f'Page changed from {old_page} but table records did not update') from error
        return self.current_client_ids()

    def set_date_range_text(self, start, end):
        """Input dates using the Ant Design date-field format shown in the UI."""
        assert start <= end, 'Use ordered dates for a valid date-range test'
        for locator, value in ((self.start_date, start), (self.end_date, end)):
            locator.click()
            locator.fill(value)
            locator.press('Tab')
        self.wait_for_table()

    def clear_date_range(self):
        clear = self.date_picker.locator('.ant-picker-clear')
        self.date_picker.hover()
        expect(clear).to_be_visible(timeout=10000)
        clear.click()
        expect(self.start_date).to_have_value('')
        expect(self.end_date).to_have_value('')
        self.wait_for_table()

    def wait_for_search_results(self, query, timeout_ms=20000):
        """Wait for the positive search results to finish rendering."""
        self.page.wait_for_function(
            """query => {
                const wrapper = document.querySelector('.table-scroll-wrapper .ant-table-wrapper');
                if (!wrapper || wrapper.querySelector('.ant-spin-spinning')) return false;
                const rows = Array.from(wrapper.querySelectorAll('tbody tr.ant-table-row'));
                return rows.length > 0 && rows.every(row => {
                    const [id, name] = row.cells;
                    return id && name && `${id.innerText} ${name.innerText}`.toLowerCase().includes(query);
                });
            }""",
            arg=query.lower(),
            timeout=timeout_ms,
        )
        return self.get_current_page_records()
