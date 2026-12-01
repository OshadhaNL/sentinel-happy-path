import re
import time
import uuid

from playwright.sync_api import Page, expect

from pages.screening.screeningPage import ScreeningPage
from pages.screening.screeningResultsPage import ScreeningResultsPage


class DailySearchNotFiltered(AssertionError):
    """Known search defect: table remains unchanged after submission."""


class ScreeningDailyPage(ScreeningPage):

    QA_PREFIX = "QA Automation Screening "

    DAILY_COLUMNS = (
        "Name",
        "Profile ID",
        "Mandatory Actions",
        "Resolved Hits",
        "Total Hits",
        "Review Required",
        "Last Modified By",
        "Created Date",
        "Last Screened Date",
    )

    def __init__(self, page: Page):
        super().__init__(page)

    # ==================================================
    # TEST DATA
    # ==================================================

    @staticmethod
    def unique_name():
        suffix = "".join(
            chr(97 + int(character, 16))
            for character in uuid.uuid4().hex[:10]
        )

        return f"QA Automation Screening {suffix}"

    # ==================================================
    # SINGLE SCREENING LOCATORS
    # ==================================================

    @property
    def individual_option(self):
        return self.page.locator(
            'input[name="entityType"][value="P"]'
        )

    @property
    def organization_option(self):
        return self.page.locator(
            'input[name="entityType"][value="O"]'
        )

    @property
    def screening_name(self):
        return self.page.locator('input[name="name"]')

    @property
    def ongoing_checkbox(self):
        return self.page.locator('input[name="ongoing"]')

    @property
    def analyze_action(self):
        return self.page.locator("main").get_by_role(
            "button",
            name=re.compile(r"\bAnalyze\s*$", re.I),
        )

    @property
    def back_to_screening_button(self):
        return ScreeningResultsPage(self.page).back

    # ==================================================
    # SINGLE SCREENING ACTIONS
    # ==================================================

    def choose_individual(self):
        self.switch_single()

        self.individual_option.check()

        expect(self.individual_option).to_be_checked()
        expect(self.organization_option).not_to_be_checked()

    def choose_organization(self):
        self.switch_single()

        self.organization_option.check()

        expect(self.organization_option).to_be_checked()
        expect(self.individual_option).not_to_be_checked()

    def set_ongoing(self, enabled=True):
        expect(self.ongoing_checkbox).to_be_visible()
        expect(self.ongoing_checkbox).to_be_enabled()

        self.ongoing_checkbox.set_checked(enabled)

        if enabled:
            expect(self.ongoing_checkbox).to_be_checked()
        else:
            expect(self.ongoing_checkbox).not_to_be_checked()

    def analyze_screening(
        self,
        name,
        ongoing=False,
        organization=False,
    ):
        if organization:
            self.choose_organization()
        else:
            self.choose_individual()

        self.screening_name.fill(name)

        expect(self.screening_name).to_have_value(name)

        self.set_ongoing(ongoing)

        expect(self.analyze_action).to_be_enabled()

        self.analyze_action.click()

        expect(
            self.back_to_screening_button
        ).to_be_visible(timeout=90000)

        results = ScreeningResultsPage(self.page)

        results.assert_loaded(name)
        results.wait_for_counts()

        print("Screening completed:", name)

        return results

    def return_to_screening(self):
        self.back_to_screening_button.click()

        expect(
            self.page.get_by_role(
                "heading",
                name="Screening",
                exact=True,
            )
        ).to_be_visible(timeout=30000)

        expect(
            self.page.get_by_text(
                "Single Screening",
                exact=True,
            )
        ).to_be_visible(timeout=30000)

    # ==================================================
    # DAILY SCREENING LOCATORS
    # ==================================================

    @property
    def daily_search_input(self):
        return self.page.get_by_placeholder(
            "Search here...",
            exact=True,
        )

    @property
    def daily_search_container(self):
        return self.page.locator(
            "main .search-box-z"
        ).filter(
            has=self.daily_search_input
        )

    @property
    def daily_search_action(self):
        return self.daily_search_container.locator(
            "button.search-btn"
        )

    @property
    def daily_clear_action(self):
        return self.daily_search_container.locator(
            "button.clear-btn"
        )

    @property
    def daily_results_table(self):
        return self.page.locator(
            "main .ant-table-content table:visible"
        ).filter(
            has=self.page.get_by_role(
                "columnheader",
                name="Profile ID",
                exact=True,
            )
        )

    @property
    def daily_record_rows(self):
        return self.daily_results_table.locator(
            "tbody tr.ant-table-row[data-row-key]:visible"
        )

    @property
    def daily_result_count(self):
        return self.page.locator(
            "main p.table-description:visible"
        ).filter(
            has_text=re.compile(
                r"Showing\s+[\d,]+\s+results?",
                re.I,
            )
        )

    @property
    def daily_loading_spinner(self):
        return self.page.locator(
            "main .ant-spin-spinning:visible"
        )

    @property
    def daily_select_all(self):
        return self.daily_results_table.locator(
            'thead input[aria-label="Select all"]'
        )

    @property
    def daily_empty_state(self):
        return self.daily_results_table.locator(
            "tbody tr.ant-table-placeholder"
        )

    @property
    def remove_action(self):
        return self.page.locator(
            "main .listing-toolbar-actions"
        ).get_by_role(
            "button",
            name=re.compile(r"\bRemove\s*$", re.I),
        )

    @property
    def remove_notification(self):
        return self.page.get_by_text(
            "Ongoing screenings removed",
            exact=True,
        ).filter(visible=True)

    # ==================================================
    # DAILY SCREENING LOADING
    # ==================================================

    def wait_daily_loading(self):
        expect(
            self.daily_loading_spinner
        ).to_have_count(0, timeout=60000)

    def result_count(self):
        expect(self.daily_result_count).to_be_visible()

        text = self.daily_result_count.inner_text()

        match = re.search(
            r"Showing\s+([\d,]+)\s+results?",
            text,
            re.I,
        )

        assert match, f"Invalid result count: {text}"

        return int(match.group(1).replace(",", ""))

    def assert_result_count(self, expected):
        expect(
            self.daily_result_count
        ).to_have_text(
            re.compile(
                rf"^\s*Showing\s+"
                rf"(?:{expected}|{expected:,})"
                rf"\s+results?\s*$",
                re.I,
            ),
            timeout=30000,
        )

    def wait_for_daily_records(
        self,
        minimum_count=1,
        timeout=60000,
    ):
        """
        Wait until the displayed count and actual rows agree.

        The current QA environment contains existing records.
        Therefore an initial zero count is not accepted as
        a completed unfiltered table load.
        """

        deadline = time.monotonic() + timeout / 1000

        last_count = None
        last_rows = None
        previous_signature = None
        stable_since = None

        while time.monotonic() < deadline:

            if self.daily_loading_spinner.count() > 0:
                previous_signature = None
                stable_since = None
                time.sleep(0.25)
                continue

            if not self.daily_result_count.is_visible():
                time.sleep(0.25)
                continue

            last_count = self.result_count()

            row_ids = self.daily_record_rows.evaluate_all(
                """rows => rows.map(
                    row => row.getAttribute('data-row-key')
                )"""
            )

            last_rows = len(row_ids)

            valid = (
                last_count >= minimum_count
                and last_count == last_rows
                and len(set(row_ids)) == last_rows
                and all(row_ids)
            )

            if last_count == 0:
                valid = (
                    valid
                    and self.daily_empty_state.is_visible()
                )

            signature = (
                last_count,
                tuple(row_ids),
            )

            if valid:

                if signature != previous_signature:
                    previous_signature = signature
                    stable_since = time.monotonic()

                elif (
                    stable_since is not None
                    and time.monotonic() - stable_since >= 1
                ):
                    return last_count

            else:
                previous_signature = None
                stable_since = None

            time.sleep(0.25)

        raise AssertionError(
            "Daily Screening table did not finish loading. "
            f"Displayed count: {last_count}, "
            f"Actual rows: {last_rows}, "
            f"Minimum expected: {minimum_count}"
        )

    def open_daily(self):
        self.switch_daily()

        expect(
            self.daily_search_input
        ).to_be_visible(timeout=30000)

        expect(
            self.daily_results_table
        ).to_be_visible(timeout=30000)

        expect(
            self.daily_result_count
        ).to_be_visible(timeout=30000)

        self.wait_for_daily_records()

    def refresh_daily(self):
        self.open(self.page.url)

        self.open_daily()

        expect(
            self.daily_search_input
        ).to_have_value("")

        self.wait_for_daily_records()

    # ==================================================
    # TABLE VALIDATION
    # ==================================================

    def assert_daily_headers(self):
        for header in self.DAILY_COLUMNS:

            expect(
                self.daily_results_table.get_by_role(
                    "columnheader",
                    name=header,
                    exact=True,
                )
            ).to_be_visible(timeout=30000)

    def daily_row_by_name(self, name):
        return self.daily_record_rows.filter(
            has=self.page.locator(
                "td:nth-child(2) button.table-link",
                has_text=re.compile(
                    rf"^\s*{re.escape(name)}\s*$",
                    re.I,
                ),
            )
        )

    def daily_row_by_id(self, profile_id):
        return self.daily_record_rows.filter(
            has=self.page.locator(
                "td:nth-child(3)",
                has_text=re.compile(
                    rf"^\s*{re.escape(profile_id)}\s*$"
                ),
            )
        )

    def get_daily_profile_id(self, row):
        expect(row).to_be_visible()

        profile_id = row.get_attribute("data-row-key")

        assert profile_id, "Missing profile ID"

        expect(
            row.locator("td").nth(2)
        ).to_have_text(profile_id)

        return profile_id

    def visible_profile_ids(self):
        return self.daily_record_rows.evaluate_all(
            """rows => rows.map(
                row => row.getAttribute('data-row-key')
            )"""
        )

    def visible_record_names(self):
        return self.daily_record_rows.evaluate_all(
            """rows => rows.map(
                row => row.cells[1].innerText.trim()
            )"""
        )

    def collect_daily_records(self, refresh=True):

        if refresh:
            self.refresh_daily()

        self.wait_for_daily_records()

        records = self.daily_record_rows.evaluate_all(
            """rows => rows.map(row => ({
                profile_id: row.getAttribute('data-row-key'),
                name: row.cells[1].innerText.trim(),
                displayed_id: row.cells[2].innerText.trim()
            }))"""
        )

        result = {}

        for record in records:

            profile_id = record["profile_id"]

            assert profile_id

            assert profile_id == record["displayed_id"]

            assert profile_id not in result, (
                f"Duplicate profile ID: {profile_id}"
            )

            result[profile_id] = record["name"]

        assert len(result) == self.result_count(), (
            "Displayed count does not match table records"
        )

        return result

    def find_daily_record(self, name, refresh=True):

        if refresh:
            self.refresh_daily()

        self.wait_for_daily_records()

        row = self.daily_row_by_name(name)

        expect(row).to_have_count(1, timeout=60000)
        expect(row).to_be_visible(timeout=60000)

        return row

    def assert_daily_record_absent(self, name):
        records = self.collect_daily_records()

        assert name.casefold() not in {
            value.casefold()
            for value in records.values()
        }, f"Unexpected Daily Screening record: {name}"

        print("Confirmed record absent:", name)

    def assert_daily_record_values(self, row):
        expect(row).to_be_visible()

        cells = row.locator("td")

        assert cells.count() == 10

        name = cells.nth(1).inner_text().strip()
        profile_id = self.get_daily_profile_id(row)

        assert name
        assert profile_id

        mandatory_actions = (
            cells.nth(3).inner_text().strip().replace(",", "")
        )

        resolved_hits = (
            cells.nth(4).inner_text().strip().replace(",", "")
        )

        total_hits = (
            cells.nth(5).inner_text().strip().replace(",", "")
        )

        assert mandatory_actions.isdigit()
        assert resolved_hits.isdigit()
        assert total_hits.isdigit()

        assert int(resolved_hits) <= int(total_hits)

        return {
            "name": name,
            "profile_id": profile_id,
            "mandatory_actions": int(mandatory_actions),
            "resolved_hits": int(resolved_hits),
            "total_hits": int(total_hits),
        }

    # ==================================================
    # DAILY SCREENING SEARCH
    # ==================================================

    def search_daily_records(self, value, *, submit="enter"):
        expect(self.daily_search_input).to_be_editable()
        self.daily_search_input.fill(value)
        expect(self.daily_search_input).to_have_value(value)
        if submit == "enter":
            self.daily_search_input.press("Enter")
        elif submit == "click":
            self.daily_search_action.click()
        else:
            raise ValueError("Unknown search submission method")
        self.wait_daily_loading()
        print("Daily Screening search:", value)

    def clear_daily_search(self):
        if self.daily_search_input.input_value():

            expect(
                self.daily_clear_action
            ).to_be_visible()

            self.daily_clear_action.click()

        expect(
            self.daily_search_input
        ).to_have_value("")

        self.wait_daily_loading()

    def assert_filtered_record(self, record):

        try:
            expect(
                self.daily_record_rows
            ).to_have_count(1, timeout=15000)

        except AssertionError as error:

            raise DailySearchNotFiltered(
                "Daily Screening search failed to filter "
                "the table.\n"
                f"Expected name: {record['name']}\n"
                f"Expected ID: {record['profile_id']}\n"
                f"Actual count: {self.result_count()}\n"
                f"Actual names: {self.visible_record_names()}"
            ) from error

        row = self.daily_record_rows.first

        expect(
            row.locator("td").nth(1)
        ).to_have_text(record["name"])

        expect(
            row.locator("td").nth(2)
        ).to_have_text(record["profile_id"])

        self.assert_result_count(1)

        print("Filtered record:", record["name"])

    # ==================================================
    # ONGOING SCREENING CREATION
    # ==================================================

    def create_ongoing_record(
        self,
        name=None,
        organization=False,
    ):
        name = name or self.unique_name()

        self.analyze_screening(
            name=name,
            ongoing=True,
            organization=organization,
        )

        self.return_to_screening()

        self.open_daily()

        row = self.find_daily_record(
            name,
            refresh=False,
        )

        profile_id = self.get_daily_profile_id(row)

        print("Created ongoing screening:", name)
        print("Profile ID:", profile_id)

        return {
            "name": name,
            "profile_id": profile_id,
        }

    def open_daily_record(self, record):
        row = self.find_daily_record(record["name"])

        assert self.get_daily_profile_id(row) == (
            record["profile_id"]
        )

        row.locator(
            "td:nth-child(2) button.table-link"
        ).click()

        results = ScreeningResultsPage(self.page)

        results.assert_loaded(record["name"])
        results.wait_for_counts()

        return results

    # ==================================================
    # CHECKBOX SELECTION
    # ==================================================

    def daily_checkbox(self, index=0):
        return self.daily_record_rows.nth(index).locator(
            'td.ant-table-selection-column '
            'input[type="checkbox"]'
        )

    def select_daily_row(self, index=0):
        checkbox = self.daily_checkbox(index)

        expect(checkbox).to_be_visible()
        expect(checkbox).to_be_enabled()

        checkbox.check()

        expect(checkbox).to_be_checked()

    def deselect_daily_row(self, index=0):
        checkbox = self.daily_checkbox(index)

        checkbox.uncheck()

        expect(checkbox).not_to_be_checked()

    def selected_daily_count(self):
        return self.daily_record_rows.locator(
            'input[type="checkbox"]:checked'
        ).count()

    def assert_selected_daily_count(self, expected):
        expect(
            self.daily_record_rows.locator(
                'input[type="checkbox"]:checked'
            )
        ).to_have_count(expected)

    def select_all_daily_rows(self):
        expect(self.daily_record_rows.first).to_be_visible()

        expect(self.daily_select_all).to_be_visible()

        self.daily_select_all.check()

        expect(self.daily_select_all).to_be_checked()

        self.assert_selected_daily_count(
            self.daily_record_rows.count()
        )

    def clear_all_daily_rows(self):

        if self.daily_select_all.is_checked():
            self.daily_select_all.uncheck()

        checked = self.daily_record_rows.locator(
            'input[type="checkbox"]:checked'
        )

        while checked.count() > 0:

            previous_count = checked.count()

            checked.first.uncheck()

            expect(checked).to_have_count(
                previous_count - 1
            )

        self.assert_selected_daily_count(0)

        expect(
            self.daily_select_all
        ).not_to_be_checked()

    # ==================================================
    # SAFE REMOVAL
    # ==================================================

    def remove_ongoing_records(self, records):

        assert records, "No records supplied for removal"

        expected_ids = {
            record["profile_id"]
            for record in records
        }

        assert len(expected_ids) == len(records)

        # Protect existing client records.

        for record in records:
            assert record["name"].startswith(
                self.QA_PREFIX
            ), "Refusing to remove a non-QA record"

        # Capture the complete table before removal.

        before = self.collect_daily_records()

        for record in records:
            assert before.get(record["profile_id"]) == (
                record["name"]
            ), (
                "Disposable record identity mismatch: "
                f"{record}"
            )

        self.clear_all_daily_rows()

        # Select only the generated QA records.

        for record in records:
            row = self.daily_row_by_id(
                record["profile_id"]
            )

            expect(row).to_have_count(1)

            expect(
                row.locator("td").nth(1)
            ).to_have_text(record["name"])

            checkbox = row.locator(
                'td.ant-table-selection-column '
                'input[type="checkbox"]'
            )

            checkbox.check()

            expect(checkbox).to_be_checked()

        # Verify exact selected Profile IDs.

        selected_ids = set(
            self.daily_record_rows.evaluate_all(
                """rows => rows.filter(row =>
                    row.querySelector(
                        'input[type="checkbox"]:checked'
                    )
                ).map(row =>
                    row.getAttribute('data-row-key')
                )"""
            )
        )

        assert selected_ids == expected_ids, (
            "Unexpected selection. Removal aborted."
        )

        self.assert_selected_daily_count(
            len(expected_ids)
        )

        # Calculate the expected remaining records.

        expected_remaining = {
            profile_id: name
            for profile_id, name in before.items()
            if profile_id not in expected_ids
        }

        expect(self.remove_action).to_be_enabled()

        self.remove_action.click()

        expect(
            self.remove_notification
        ).to_be_visible(timeout=30000)

        print(
            "Removal notification: "
            "Ongoing screenings removed"
        )

        # The application may retain stale table rows
        # after successful removal.
        # Reload before verifying persisted deletion.

        deadline = time.monotonic() + 60

        after = None

        while time.monotonic() < deadline:

            after = self.collect_daily_records(
                refresh=True
            )

            if after == expected_remaining:
                break

            unexpected_missing = (
                    set(expected_remaining) - set(after)
            )

            assert not unexpected_missing, (
                "Unexpected existing records are missing: "
                f"{unexpected_missing}"
            )

            time.sleep(1)

        assert after == expected_remaining, (
            "Unexpected records after removal.\n"
            f"Expected count: {len(expected_remaining)}\n"
            f"Actual count: {len(after)}\n"
            f"Remaining target IDs: "
            f"{expected_ids.intersection(after)}"
        )

        # Verify each removed record is absent.

        for record in records:
            assert record["profile_id"] not in after

            print(
                "Removed QA record:",
                record["name"],
                record["profile_id"],
            )

        print("Records before removal:", len(before))
        print("Records after removal:", len(after))

        print("Persisted removal verified successfully")
    # ==================================================
    # AUTOMATIC CLEANUP
    # ==================================================

    def cleanup_ongoing_record(self, record):

        assert record["name"].startswith(self.QA_PREFIX)

        records = self.collect_daily_records()

        profile_id = record["profile_id"]

        if profile_id not in records:

            print(
                "QA record already absent:",
                record["name"],
            )

            return

        assert records[profile_id] == record["name"]

        self.remove_ongoing_records([record])

    def cleanup_ongoing_name(self, name):

        assert name.startswith(self.QA_PREFIX)

        records = self.collect_daily_records()

        matches = [
            {
                "name": record_name,
                "profile_id": profile_id,
            }
            for profile_id, record_name in records.items()
            if record_name == name
        ]

        assert len(matches) <= 1, (
            "Duplicate generated QA name detected"
        )

        if matches:
            self.remove_ongoing_records(matches)

    # ==================================================
    # ORGANIZATION SCREENING
    # ==================================================

    @property
    def organization_name_input(self):
        return self.page.get_by_placeholder(
            "Enter organisation name",
            exact=True,
        )

    @property
    def registered_country_select(self):
        return self.page.locator(
            "main .ant-select:visible"
        )

    @property
    def country_options(self):
        return self.page.locator(
            ".ant-select-dropdown:visible "
            ".ant-select-item-option"
        )

    def choose_registered_country(self, country):

        self.choose_organization()

        expect(
            self.registered_country_select
        ).to_have_count(1, timeout=30000)

        self.registered_country_select.click()

        search = self.registered_country_select.locator(
            'input[role="combobox"]'
        )

        if search.count() == 1 and search.is_editable():
            search.fill(country)

        option = self.country_options.filter(
            has_text=re.compile(
                rf"^\s*{re.escape(country)}\s*$",
                re.I,
            )
        )

        expect(option).to_have_count(1, timeout=30000)
        expect(option).to_be_visible()

        option.click()

        expect(
            self.registered_country_select.locator(
                ".ant-select-selection-item"
            )
        ).to_have_text(country)

        print("Registered country selected:", country)

    def assert_organization_fields(self):

        self.choose_organization()

        expect(
            self.organization_name_input
        ).to_be_visible()

        expect(
            self.registered_country_select
        ).to_have_count(1)

        expect(
            self.registered_country_select
        ).to_be_visible()

        expect(self.ongoing_checkbox).to_be_visible()
        expect(self.analyze_action).to_be_visible()

        expect(
            self.page.locator(
                'input[name="gender"]:visible'
            )
        ).to_have_count(0)

        expect(
            self.page.get_by_placeholder(
                "Pick date of birth"
            )
        ).to_have_count(0)

        expect(
            self.page.get_by_placeholder(
                "Enter citizenship"
            )
        ).to_have_count(0)