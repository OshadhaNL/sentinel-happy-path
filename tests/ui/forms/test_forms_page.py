
import re
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.forms.formsPage import FormsPage
from pages.forms.formsCommonPage import FormsCommonPage


@pytest.mark.ui
class TestFormsPage:

    # ==========================================================
    # GENERAL FORMS PAGE UI
    # ==========================================================

    def test_positive_forms_navigation_visible(
        self, forms_page
    ):
        expect(
            forms_page.navigation_link
        ).to_be_visible()

    def test_positive_forms_page_loaded(
        self, forms_page
    ):
        forms_page.assert_loaded()

    def test_positive_forms_heading(
        self, forms_page
    ):
        expect(forms_page.heading).to_have_text(
            "Forms"
        )

    # ==========================================================
    # SAVED AND COMPLETED FORMS TABS
    # ==========================================================

    def test_positive_saved_forms_tab_visible(
        self, forms_page
    ):
        expect(
            forms_page.saved_forms_tab
        ).to_be_visible()

    def test_positive_completed_forms_tab_visible(
        self, forms_page
    ):
        expect(
            forms_page.completed_forms_tab
        ).to_be_visible()

    def test_positive_saved_forms_selected_by_default(
        self, forms_page
    ):
        expect(
            forms_page.saved_forms_tab
        ).to_have_class(
            re.compile(r"\bactive\b")
        )

    def test_positive_switch_to_completed_forms(
        self, forms_page
    ):
        forms_page.switch_completed_forms()

    def test_positive_switch_back_to_saved_forms(
        self, forms_page
    ):
        forms_page.switch_completed_forms()
        forms_page.switch_saved_forms()

    def test_positive_only_one_active_tab(
        self, forms_page
    ):
        expect(
            forms_page.active_tab
        ).to_have_count(1)

        forms_page.switch_completed_forms()

        expect(
            forms_page.active_tab
        ).to_have_count(1)

    # ==========================================================
    # NEW FORM BUTTON AND NAVIGATION
    # ==========================================================

    def test_positive_new_form_button_visible(
        self, forms_page
    ):
        expect(
            forms_page.new_form_button
        ).to_be_visible()

        expect(
            forms_page.new_form_button
        ).to_be_enabled()

    def test_positive_new_form_icon_visible(
        self, forms_page
    ):
        expect(
            forms_page.new_form_icon
        ).to_be_visible()

    def test_positive_open_new_form(
        self, forms_page
    ):
        forms_page.open_new_form()

    def test_positive_return_to_forms_listing(
        self, forms_page
    ):
        forms_page.open_new_form()
        forms_page.return_to_listing()

    def test_positive_forms_refresh(
        self, forms_page
    ):
        forms_page.page.reload()
        forms_page.assert_loaded()

    # ==========================================================
    # TABLE HEADERS
    # ==========================================================

    @pytest.mark.parametrize(
        "tab",
        ["saved", "completed"],
    )
    def test_positive_table_headers(
        self, forms_page, tab
    ):
        if tab == "completed":
            forms_page.switch_completed_forms()
        else:
            forms_page.switch_saved_forms()

        forms_page.assert_headers()

    # ==========================================================
    # TABLE RECORD VISIBILITY
    # ==========================================================

    @pytest.mark.parametrize(
        "tab",
        ["saved", "completed"],
    )
    def test_positive_table_records_visible(
        self, forms_page, tab
    ):
        if tab == "completed":
            forms_page.switch_completed_forms()
        else:
            forms_page.switch_saved_forms()

        forms_page.wait_for_table(
            require_records=True
        )

        assert forms_page.record_count() > 0, (
            f"No records found in {tab} forms"
        )

    # ==========================================================
    # TABLE RECORD VALUES
    # ==========================================================

    @pytest.mark.parametrize(
        "tab",
        ["saved", "completed"],
    )
    def test_positive_table_record_values(
        self, forms_page, tab
    ):
        if tab == "completed":
            forms_page.switch_completed_forms()
        else:
            forms_page.switch_saved_forms()

        forms_page.wait_for_table(
            require_records=True
        )

        record_ids = forms_page.record_ids()

        assert record_ids, (
            f"No records found in {tab} forms"
        )

        print(
            f"\nValidating {len(record_ids)} "
            f"records in {tab} forms"
        )

        for record_id in record_ids:
            row = forms_page.row_by_id(record_id)

            forms_page.assert_record_values(row)

            print(
                f"Record validated: {record_id}"
            )

    # ==========================================================
    # RECORD DATE VALIDATION
    # ==========================================================

    @pytest.mark.parametrize(
        "tab",
        ["saved", "completed"],
    )
    def test_positive_record_dates(
        self, forms_page, tab
    ):
        if tab == "completed":
            forms_page.switch_completed_forms()
        else:
            forms_page.switch_saved_forms()

        forms_page.wait_for_table(
            require_records=True
        )

        record_ids = forms_page.record_ids()

        assert record_ids, (
            f"No records found in {tab} forms"
        )

        for record_id in record_ids:
            row = forms_page.row_by_id(record_id)

            forms_page.assert_record_dates(row)

    # ==========================================================
    # COMPLETED FORM SIGNATURE STATUS
    # ==========================================================

    def test_positive_completed_signature_status(
        self, forms_page
    ):
        forms_page.switch_completed_forms()

        forms_page.wait_for_table(
            require_records=True
        )

        record_ids = forms_page.record_ids()

        assert record_ids, (
            "No completed form records found"
        )

        for record_id in record_ids:
            row = forms_page.row_by_id(record_id)

            expect(row).to_be_visible()

            parties = forms_page.involved_parties(
                row
            )

            received = (
                forms_page.received_signature_icons(
                    row
                )
            )

            party_count = parties.count()

            assert party_count > 0, (
                f"No involved parties "
                f"for record {record_id}"
            )

            expect(received).to_have_count(
                party_count
            )

    # ==========================================================
    # INVOLVED PARTY VALIDATION
    # ==========================================================

    @pytest.mark.parametrize(
        "tab",
        ["saved", "completed"],
    )
    def test_positive_involved_party_names(
        self, forms_page, tab
    ):
        if tab == "completed":
            forms_page.switch_completed_forms()
        else:
            forms_page.switch_saved_forms()

        forms_page.wait_for_table(
            require_records=True
        )

        record_ids = forms_page.record_ids()

        assert record_ids, (
            f"No records found in {tab} forms"
        )

        for record_id in record_ids:
            row = forms_page.row_by_id(record_id)

            expect(row).to_be_visible()

            parties = forms_page.involved_parties(
                row
            )

            party_names = parties.all_inner_texts()

            for party_name in party_names:
                assert party_name.strip(), (
                    f"Empty involved party name "
                    f"for record {record_id}"
                )

    # ==========================================================
    # PAGINATION UI
    # ==========================================================

    def test_positive_pagination_visible(
        self, forms_page
    ):
        forms_page.wait_for_table(
            require_records=True
        )

        expect(
            forms_page.pagination
        ).to_be_visible()

        expect(
            forms_page.previous_page
        ).to_be_visible()

        expect(
            forms_page.next_page
        ).to_be_visible()

    def test_positive_first_page_selected(
        self, forms_page
    ):
        forms_page.wait_for_table(
            require_records=True
        )

        assert (
            forms_page.current_page_number() == 1
        )

    # ==========================================================
    # PAGINATION FUNCTIONALITY
    # ==========================================================

    def test_positive_next_page_navigation(
        self, forms_page
    ):
        forms_page.wait_for_table(
            require_records=True
        )

        if forms_page.next_page.get_attribute(
            "aria-disabled"
        ) == "true":
            pytest.skip(
                "Saved Forms contains only one page"
            )

        forms_page.go_next()

        assert (
            forms_page.current_page_number() == 2
        )

    def test_positive_previous_page_navigation(
        self, forms_page
    ):
        forms_page.wait_for_table(
            require_records=True
        )

        if forms_page.next_page.get_attribute(
            "aria-disabled"
        ) == "true":
            pytest.skip(
                "Saved Forms contains only one page"
            )

        forms_page.go_next()
        forms_page.go_previous()

        assert (
            forms_page.current_page_number() == 1
        )

    def test_positive_page_number_navigation(
        self, forms_page
    ):
        forms_page.wait_for_table(
            require_records=True
        )

        if forms_page.page_numbers.count() < 2:
            pytest.skip(
                "Multiple pages are required"
            )

        forms_page.go_to_page(2)

        assert (
            forms_page.current_page_number() == 2
        )

    # ==========================================================
    # NEGATIVE DUPLICATE RECORD VALIDATION
    # ==========================================================

    @pytest.mark.parametrize(
        "tab",
        ["saved", "completed"],
    )
    def test_negative_duplicate_records(
        self, forms_page, tab
    ):
        if tab == "completed":
            forms_page.switch_completed_forms()
        else:
            forms_page.switch_saved_forms()

        forms_page.wait_for_table(
            require_records=True
        )

        forms_page.assert_unique_records()

    def test_negative_duplicate_records_across_pages(
        self, forms_page
    ):
        forms_page.wait_for_table(
            require_records=True
        )

        collected = set()

        while True:
            ids = forms_page.record_ids()

            assert ids, (
                "No records found on current page"
            )

            assert len(ids) == len(set(ids)), (
                "Duplicate records found "
                "on the same page"
            )

            duplicate_ids = collected.intersection(
                ids
            )

            assert not duplicate_ids, (
                f"Duplicate records found across "
                f"pages: {duplicate_ids}"
            )

            collected.update(ids)

            if forms_page.next_page.get_attribute(
                "aria-disabled"
            ) == "true":
                break

            forms_page.go_next()

    # ==========================================================
    # NEGATIVE PAGINATION VALIDATION
    # ==========================================================

    def test_negative_previous_disabled_on_first_page(
        self, forms_page
    ):
        forms_page.wait_for_table(
            require_records=True
        )

        forms_page.assert_previous_disabled()

    def test_negative_next_disabled_on_last_page(
        self, forms_page
    ):
        forms_page.wait_for_table(
            require_records=True
        )

        while forms_page.next_page.get_attribute(
            "aria-disabled"
        ) != "true":
            forms_page.go_next()

        forms_page.assert_next_disabled()

    # ==========================================================
    # OPEN EXISTING FORM RECORDS
    # ==========================================================

    @pytest.mark.parametrize(
        "tab",
        ["saved", "completed"],
    )
    def test_positive_open_existing_form(
        self, forms_page, tab
    ):
        if tab == "completed":
            forms_page.switch_completed_forms()
        else:
            forms_page.switch_saved_forms()

        forms_page.wait_for_table(
            require_records=True
        )

        rows = forms_page.rows.filter(
            has=forms_page.page.locator(
                "button.form-address-link"
            )
        )

        if rows.count() == 0:
            pytest.skip(
                "No clickable form records available"
            )

        record_id = forms_page.record_id(
            rows.first
        )

        row = forms_page.row_by_id(record_id)

        expected_type = forms_page.form_type(
            row
        ).inner_text().strip()

        forms_page.open_record(row)

        form = FormsCommonPage(
            forms_page.page
        )

        form.assert_form_loaded()

        assert (
            form.selected_form_type() == expected_type
        ), (
            f"Incorrect form type opened for "
            f"record {record_id}"
        )

    # ==========================================================
    # NEGATIVE UNAUTHORIZED ACCESS
    # ==========================================================

    def test_negative_direct_forms_access_without_login(
        self, page, base_url
    ):
        parsed = urlsplit(base_url)

        url = (
            f"{parsed.scheme}://{parsed.netloc}"
            f"{FormsPage.PATH}"
        )

        page.goto(url)

        expect(page).to_have_url(
            re.compile(
                r".*/nolimit/login/?(?:\?.*)?$"
            ),
            timeout=30000,
        )

        expect(
            page.get_by_role(
                "heading",
                name="Log in",
                exact=True,
            )
        ).to_be_visible()
