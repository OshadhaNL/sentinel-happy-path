
import re
import json
from datetime import datetime
from urllib.parse import urlsplit, parse_qs

from playwright.sync_api import expect

from pages.onboarding.onboardingCommonPage import (
    OnboardingCommonPage,
)


class PendingOnboardingPage(OnboardingCommonPage):

    HEADERS = [
        "Reference ID",
        "Name",
        "Type",
        "Status",
        "Created Date",
        "Last Update",
        "Created By",
    ]

    PAGE_SIZES = [10, 20, 50, 100]

    def __init__(self, page):
        super().__init__(page)

        self.table = self.onboarding_container.locator(
            "table:visible"
        ).filter(
            has=page.get_by_role(
                "columnheader",
                name="Reference ID",
                exact=True,
            )
        )

        self.rows = self.table.locator(
            "tbody tr.ant-table-row"
            "[data-row-key]:visible"
        )

        self.loading_spinner = (
            self.onboarding_container.locator(
                ".ant-spin-spinning:visible"
            )
        )

        self.empty_state = self.table.locator(
            "tr.ant-table-placeholder "
            ".ant-empty-description"
        )

        self.pagination = (
            self.onboarding_container.locator(
                "ul.ant-pagination:visible"
            )
        )

        self.previous_page = self.pagination.locator(
            ".ant-pagination-prev"
        )

        self.next_page = self.pagination.locator(
            ".ant-pagination-next"
        )

        self.active_page = self.pagination.locator(
            ".ant-pagination-item-active"
        )

        self.page_numbers = self.pagination.locator(
            "li.ant-pagination-item"
        )

        self.created_by_label = (
            self.onboarding_container.get_by_text(
                "Created By",
                exact=True,
            ).filter(
                visible=True
            )
        )

        self.analyst_dropdown = (
            self.onboarding_container.locator(
                ".ant-select"
            ).filter(
                has=page.locator(
                    "input[role='combobox']"
                )
            ).filter(
                has_not=page.locator(
                    ".ant-select-selection-item"
                    "[title$=' / page']"
                )
            )
        )

    # ==========================================================
    # TABLE LOADING
    # ==========================================================

    def open_pending(self):
        super().open_pending()

        self.wait_for_table()

    def wait_for_table(self, require_records=False):
        expect(self.table).to_be_visible(
            timeout=30000
        )

        expect(self.loading_spinner).to_have_count(
            0,
            timeout=60000,
        )

        if require_records:
            expect(self.rows.first).to_be_visible(
                timeout=30000
            )

        else:
            expect(
                self.rows.first.or_(
                    self.empty_state
                ).first
            ).to_be_visible(timeout=30000)

        expect(self.loading_spinner).to_have_count(
            0,
            timeout=60000,
        )

    def wait_for_records_matching(
        self,
        column,
        value,
        exact=False,
        allow_empty=False,
        timeout=30000,
    ):
        self.page.wait_for_function(
            """
            args => {
                const root = document.querySelector(
                    'main .onboarding-page'
                );

                if (!root) return false;

                const visible = el =>
                    el.getClientRects().length > 0;

                const loading = Array.from(
                    root.querySelectorAll(
                        '.ant-spin-spinning'
                    )
                ).some(visible);

                if (loading) return false;

                const table = Array.from(
                    root.querySelectorAll('table')
                ).find(table =>
                    visible(table) &&
                    Array.from(
                        table.querySelectorAll('th')
                    ).some(
                        th => th.innerText.trim()
                            === 'Reference ID'
                    )
                );

                if (!table) return false;

                const rows = Array.from(
                    table.querySelectorAll(
                        'tbody tr.ant-table-row'
                        + '[data-row-key]'
                    )
                ).filter(visible);

                if (!rows.length) {
                    const empty = table.querySelector(
                        'tr.ant-table-placeholder'
                    );

                    return args.allowEmpty &&
                        empty && visible(empty);
                }

                const expected = args.value
                    .trim().toLowerCase();

                return rows.every(row => {
                    const cells = row.querySelectorAll(
                        ':scope > td'
                    );

                    const cell = cells[args.column];

                    if (!cell) return false;

                    const actual = cell.innerText
                        .trim().toLowerCase();

                    return args.exact
                        ? actual === expected
                        : actual.includes(expected);
                });
            }
            """,
            arg={
                "column": column,
                "value": value,
                "exact": exact,
                "allowEmpty": allow_empty,
            },
            timeout=timeout,
        )

        self.wait_for_table(
            require_records=not allow_empty
        )

    # ==========================================================
    # TABLE RECORDS
    # ==========================================================

    def assert_headers(self):
        expect(
            self.table.get_by_role("columnheader")
        ).to_have_text(self.HEADERS)

    def row_ids(self):
        return self.rows.evaluate_all(
            """
            rows => rows.map(
                row => row.getAttribute('data-row-key')
            )
            """
        )

    def row_by_id(self, reference_id):
        return self.rows.and_(
            self.page.locator(
                "tr[data-row-key="
                + json.dumps(str(reference_id))
                + "]"
            )
        )

    def record_snapshots(self):
        self.wait_for_table()

        return self.rows.evaluate_all(
            """
            rows => rows.map(row => ({
                id: row.getAttribute('data-row-key'),
                cells: Array.from(
                    row.querySelectorAll(':scope > td')
                ).map(
                    cell => cell.innerText.trim()
                ),
                href: row.querySelector(
                    'td:first-child a.table-link'
                )?.getAttribute('href') || ''
            }))
            """
        )

    def first_record(self):
        self.wait_for_table()
        from config.tenant_loader import active
        if active() and self.empty_state.is_visible() and not self.rows.count():
            import pytest
            pytest.skip("BLOCKED: no pending records in current tenant")
        self.wait_for_table(require_records=True)
        records = self.record_snapshots()

        assert records, (
            "No pending onboarding records found"
        )

        return records[0]

    def assert_unique_records(self):
        ids = self.row_ids()

        assert all(ids), (
            "One or more records have missing IDs"
        )

        assert len(ids) == len(set(ids)), (
            f"Duplicate reference IDs found: {ids}"
        )

    def assert_record_values(self, record):
        reference_id = record["id"]
        cells = record["cells"]

        assert reference_id, (
            "Reference ID is missing"
        )

        assert len(cells) == 7, (
            f"Incorrect column count: {reference_id}"
        )

        assert cells[0] == reference_id, (
            f"Reference ID mismatch: {reference_id}"
        )

        for index, value in enumerate(cells):
            assert value.strip(), (
                f"{self.HEADERS[index]} is empty "
                f"for record {reference_id}"
            )

        assert cells[2].casefold() in (
            "individual",
            "entity",
        ), (
            f"Invalid client type: {cells[2]}"
        )

        self.assert_record_dates(record)

        self.assert_record_link(record)

    # ==========================================================
    # DATE VALIDATION
    # ==========================================================

    @staticmethod
    def parse_date(value):
        normalized = " ".join(value.split())

        formats = (
            "%B %d, %Y %I:%M %p",
            "%b %d, %Y %I:%M %p",
            "%B %d, %Y",
            "%b %d, %Y",
            "%d-%m-%Y %I:%M %p",
            "%d-%m-%Y",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
        )

        for date_format in formats:
            try:
                return datetime.strptime(
                    normalized,
                    date_format,
                )

            except ValueError:
                continue

        raise AssertionError(
            f"Unsupported date format: {value!r}"
        )

    def assert_record_dates(self, record):
        cells = record["cells"]

        created_text = cells[4]
        updated_text = cells[5]

        created = self.parse_date(created_text)

        if updated_text.strip().upper() == "N/A":
            return

        updated = self.parse_date(updated_text)

        assert updated >= created, (
            "Last Update is earlier than Created Date.\n"
            f"Reference ID: {record['id']}\n"
            f"Created Date: {created_text}\n"
            f"Last Update: {updated_text}"
        )

    # ==========================================================
    # REFERENCE ID NAVIGATION
    # ==========================================================

    def assert_record_link(self, record):
        reference_id = record["id"]
        kind = record["cells"][2].casefold()

        parsed = urlsplit(record["href"])
        query = parse_qs(parsed.query)

        assert parsed.path.endswith(
            f"/onboarding/{kind}/process"
        ), (
            f"Incorrect record URL: {record['href']}"
        )

        assert query.get("client") == [
            reference_id
        ], (
            f"Client ID mismatch: {record['href']}"
        )

        assert query.get("step"), (
            f"Missing onboarding step: {record['href']}"
        )

    def open_record(self, reference_id):
        row = self.row_by_id(reference_id)

        expect(row).to_have_count(1)

        expect(row).to_be_visible()

        record = row.evaluate(
            """
            row => ({
                id: row.getAttribute('data-row-key'),
                cells: Array.from(
                    row.querySelectorAll(':scope > td')
                ).map(cell => cell.innerText.trim()),
                href: row.querySelector(
                    'td:first-child a.table-link'
                )?.getAttribute('href') || ''
            })
            """
        )

        self.assert_record_link(record)

        kind = record["cells"][2].casefold()

        expected_step = parse_qs(
            urlsplit(record["href"]).query
        )["step"][0]

        row.locator(
            "td:first-child a.table-link"
        ).click()

        self.assert_process_navigation(
            kind,
            expected_step=expected_step,
            reference_id=reference_id,
        )

    # ==========================================================
    # SEARCH
    # ==========================================================

    def submit_search(self, value):
        expect(self.search).to_be_visible()

        self.search.fill(value)

        expect(self.search).to_have_value(value)

        self.search_button.click()

    def search_reference(self, reference_id):
        self.submit_search(reference_id)

        self.wait_for_records_matching(
            column=0,
            value=reference_id,
            exact=True,
        )

        expect(
            self.row_by_id(reference_id)
        ).to_have_count(1)

    def search_name(self, name, exact=False):
        self.submit_search(name)

        self.wait_for_records_matching(
            column=1,
            value=name,
            exact=exact,
        )

    def assert_empty_results(self):
        expect(self.rows).to_have_count(
            0,
            timeout=30000,
        )

        expect(self.empty_state).to_be_visible(
            timeout=30000
        )

        self.wait_for_table()

    def clear_search(self):
        if self.search.input_value():
            expect(
                self.clear_button
            ).to_be_visible()

            self.clear_button.click()

        expect(self.search).to_have_value("")

        self.search_button.click()

        self.wait_for_table()

    # ==========================================================
    # ANALYST FILTER
    # ==========================================================

    def analyst_filter(self):
        return self.onboarding_container.locator(
            ".ant-select-single.ant-select-allow-clear:visible"
        )

    def open_analyst_options(self):
        dropdown = self.analyst_filter()
        expect(dropdown).to_have_count(1)
        expect(dropdown).to_be_visible()
        combo = dropdown.get_by_role("combobox")
        if combo.get_attribute("aria-expanded") != "true":
            dropdown.locator(".ant-select-selector").click()
        expect(combo).to_have_attribute("aria-expanded", "true")
        options = self.analyst_options()
        expect(options.first).to_be_visible(timeout=15000)
        return options

    def analyst_options(self):
        return self.page.locator(
            ".ant-select-dropdown:visible .rc-virtual-list-holder-inner .ant-select-item-option"
        )

    def available_analysts(self):
        options = self.open_analyst_options()

        expect(options.first.locator(".ant-select-item-option-content")).to_have_text(re.compile(r"\S"), timeout=15000)
        names = [
            name.strip()
            for name in options.locator(
                ".ant-select-item-option-content"
            ).all_inner_texts()
            if name.strip()
        ]

        self.page.keyboard.press("Escape")
        expect(self.analyst_filter().get_by_role("combobox")).to_have_attribute("aria-expanded", "false")

        assert names, (
            "No analysts are available"
        )

        return list(dict.fromkeys(names))

    def select_analyst(self, analyst_name):
        options = self.open_analyst_options()

        option = options.filter(
            has=self.page.locator(
                ".ant-select-item-option-content"
            ).get_by_text(
                analyst_name,
                exact=True,
            )
        )

        expect(option.first).to_be_visible()
        assert option.count() == 1, f"Ambiguous analyst display name: {analyst_name!r}"
        option.click()

        expect(
            self.analyst_filter().locator(
                ".ant-select-selection-item"
            )
        ).to_have_text(analyst_name)

        expect(
            self.page.locator(
                ".ant-select-dropdown:visible"
            )
        ).to_have_count(0)

    def filter_by_analyst(
        self,
        analyst_name,
        allow_empty=False,
    ):
        self.select_analyst(analyst_name)

        self.wait_for_records_matching(
            column=6,
            value=analyst_name,
            exact=True,
            allow_empty=allow_empty,
        )

    def clear_analyst(self):
        dropdown = self.analyst_filter()

        dropdown.hover()

        clear = dropdown.locator(
            ".ant-select-clear"
        )

        expect(clear).to_be_visible()

        clear.click()

        expect(
            dropdown.locator(
                ".ant-select-selection-placeholder"
            )
        ).to_have_text("Filter by Analyst")

        self.wait_for_table()

    # ==========================================================
    # PAGINATION
    # ==========================================================

    def current_page_number(self):
        if not self.active_page.count() and not self.next_page.count():
            return 1
        expect(self.active_page).to_be_visible()

        return int(
            self.active_page.inner_text().strip()
        )

    def has_next_page(self):
        if not self.next_page.count():
            return False
        return (
            self.next_page.get_attribute(
                "aria-disabled"
            ) != "true"
        )

    def wait_for_page_change(self, old_ids):
        self.page.wait_for_function(
            """
            oldIds => {
                const root = document.querySelector(
                    'main .onboarding-page'
                );

                if (!root) return false;

                const visible = el =>
                    el.getClientRects().length > 0;

                if (Array.from(
                    root.querySelectorAll(
                        '.ant-spin-spinning'
                    )
                ).some(visible)) {
                    return false;
                }

                const ids = Array.from(
                    root.querySelectorAll(
                        'tbody tr.ant-table-row'
                        + '[data-row-key]'
                    )
                ).filter(visible).map(
                    row => row.getAttribute(
                        'data-row-key'
                    )
                );

                return ids.length > 0 &&
                    JSON.stringify(ids) !==
                    JSON.stringify(oldIds);
            }
            """,
            arg=old_ids,
            timeout=30000,
        )

        self.wait_for_table(
            require_records=True
        )

    def go_next(self):
        self.wait_for_table(
            require_records=True
        )

        old_ids = self.row_ids()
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
        self.wait_for_table(
            require_records=True
        )

        old_ids = self.row_ids()
        old_page = self.current_page_number()

        expect(
            self.previous_page.locator("button")
        ).to_be_enabled()

        self.previous_page.locator("button").click()

        expect(self.active_page).to_have_text(
            str(old_page - 1)
        )

        self.wait_for_page_change(old_ids)

    def go_to_page(self, number):
        if self.current_page_number() == number:
            return

        old_ids = self.row_ids()

        self.pagination.locator(
            f'li.ant-pagination-item[title="{number}"]'
        ).click()

        expect(self.active_page).to_have_text(
            str(number)
        )

        self.wait_for_page_change(old_ids)

    def change_page_size(self, size):
        assert size in self.PAGE_SIZES

        self.page_size_select(size)

        self.wait_for_table(
            require_records=True
        )

        self.page.wait_for_function(
            """
            size => {
                const rows = Array.from(
                    document.querySelectorAll(
                        'main tbody tr.ant-table-row'
                        + '[data-row-key]'
                    )
                ).filter(
                    row => row.getClientRects().length
                );

                return rows.length > 0 &&
                    rows.length <= size;
            }
            """,
            arg=size,
            timeout=30000,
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
