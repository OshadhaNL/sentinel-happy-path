
import uuid

import pytest
from playwright.sync_api import expect


@pytest.mark.ui
class TestPendingOnboarding:

    # ==========================================================
    # GENERAL UI
    # ==========================================================

    def test_positive_pending_onboarding_loaded(
        self,
        pending_onboarding,
    ):
        pending_onboarding.assert_loaded()

        pending_onboarding.assert_active_tab(
            "pending"
        )

        pending_onboarding.wait_for_table()

    def test_positive_pending_tab_icon(
        self,
        pending_onboarding,
    ):
        expect(
            pending_onboarding.pending_tab.locator(
                "i.fa-pause-circle"
            )
        ).to_be_visible()

    def test_positive_search_controls(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        expect(onboarding.search).to_be_visible()

        expect(onboarding.search).to_be_editable()

        expect(
            onboarding.search
        ).to_have_attribute(
            "placeholder",
            "Search by Reference ID or Client name",
        )

        expect(
            onboarding.search_button
        ).to_be_visible()

        expect(
            onboarding.search_button
        ).to_be_enabled()

        expect(
            onboarding.search_button.locator(
                "i.fa-search"
            )
        ).to_be_visible()

    def test_positive_clear_search_control(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        expect(
            onboarding.clear_button
        ).to_be_hidden()

        onboarding.search.fill("Automation")

        expect(
            onboarding.clear_button
        ).to_be_visible()

        expect(
            onboarding.clear_button.locator(
                "i.fa-times-circle"
            )
        ).to_be_visible()

        onboarding.clear_button.click()

        expect(
            onboarding.search
        ).to_have_value("")

        expect(
            onboarding.clear_button
        ).to_be_hidden()

    # ==========================================================
    # TABLE
    # ==========================================================

    def test_positive_table_headers(
        self,
        pending_onboarding,
    ):
        pending_onboarding.assert_headers()

    def test_positive_table_records_visible(
        self,
        pending_onboarding,
    ):
        pending_onboarding.wait_for_table(
            require_records=True
        )

        assert pending_onboarding.rows.count() > 0

    def test_positive_table_record_values(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        records = onboarding.record_snapshots()

        assert records, (
            "No pending onboarding records"
        )

        for record in records:
            onboarding.assert_record_values(
                record
            )

    def test_positive_reference_ids_match_links(
        self,
        pending_onboarding,
    ):
        records = (
            pending_onboarding.record_snapshots()
        )

        assert records

        for record in records:
            pending_onboarding.assert_record_link(
                record
            )

    def test_positive_created_and_updated_dates(
        self,
        pending_onboarding,
    ):
        records = (
            pending_onboarding.record_snapshots()
        )

        assert records

        for record in records:
            pending_onboarding.assert_record_dates(
                record
            )

    def test_negative_duplicate_reference_ids(
        self,
        pending_onboarding,
    ):
        pending_onboarding.wait_for_table(
            require_records=True
        )

        pending_onboarding.assert_unique_records()

    # ==========================================================
    # SEARCH FUNCTIONALITY
    # ==========================================================

    def test_positive_search_by_reference_id(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        record = onboarding.first_record()

        reference_id = record["id"]

        onboarding.search_reference(
            reference_id
        )

        assert onboarding.row_ids() == [
            reference_id
        ]

    def test_positive_search_by_client_name(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        record = onboarding.first_record()

        name = record["cells"][1]

        onboarding.search_name(name)

        assert record["id"] in (
            onboarding.row_ids()
        ), (
            "Expected client is missing "
            "from search results"
        )

    def test_positive_search_by_partial_client_name(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        record = onboarding.first_record()

        name = record["cells"][1]

        partial_name = name[
            :max(1, len(name) // 2)
        ]

        onboarding.search_name(partial_name)

        records = onboarding.record_snapshots()

        assert records

        for result in records:
            assert (
                partial_name.casefold()
                in result["cells"][1].casefold()
            )

    def test_positive_search_case_insensitive(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        record = onboarding.first_record()

        name = record["cells"][1]

        onboarding.search_name(
            name.swapcase()
        )

        records = onboarding.record_snapshots()

        assert records

        for result in records:
            assert (
                name.casefold()
                in result["cells"][1].casefold()
            )

    def test_positive_clear_search_restores_records(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        onboarding.wait_for_table(
            require_records=True
        )

        original_ids = onboarding.row_ids()

        reference_id = original_ids[0]

        onboarding.search_reference(
            reference_id
        )

        onboarding.clear_search()

        if len(original_ids) > 1:
            onboarding.wait_for_page_change(
                [reference_id]
            )

        assert onboarding.row_ids() == (
            original_ids
        ), (
            "Original records were not restored "
            "after clearing search"
        )

    def test_positive_empty_search_displays_records(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        onboarding.wait_for_table(
            require_records=True
        )

        original_ids = onboarding.row_ids()

        onboarding.submit_search("")

        onboarding.wait_for_table(
            require_records=True
        )

        assert onboarding.row_ids() == (
            original_ids
        )

    def test_negative_search_nonexistent_reference_id(
        self,
        pending_onboarding,
    ):
        reference_id = (
            "SENTINEL"
            + uuid.uuid4().hex.upper()
        )

        pending_onboarding.submit_search(
            reference_id
        )

        pending_onboarding.assert_empty_results()

    def test_negative_search_nonexistent_client_name(
        self,
        pending_onboarding,
    ):
        name = (
            "Nonexistent Automation "
            + uuid.uuid4().hex
        )

        pending_onboarding.submit_search(name)

        pending_onboarding.assert_empty_results()

    def test_negative_search_special_characters(
        self,
        pending_onboarding,
    ):
        query = (
            "!@#$%^&*"
            + uuid.uuid4().hex[:12]
        )

        pending_onboarding.submit_search(query)

        pending_onboarding.assert_empty_results()

    def test_negative_search_empty_state_recovery(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        onboarding.submit_search(
            "Missing-" + uuid.uuid4().hex
        )

        onboarding.assert_empty_results()

        onboarding.clear_search()

        onboarding.wait_for_table(
            require_records=True
        )

        assert onboarding.rows.count() > 0

    # ==========================================================
    # CREATED BY FILTER
    # ==========================================================

    def test_positive_created_by_filter_controls(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        expect(
            onboarding.page.locator("label").filter(
                has_text="Created By"
            )
        ).to_be_visible()

        dropdown = onboarding.analyst_filter()

        expect(dropdown).to_be_visible()

        expect(
            dropdown.locator(
                ".ant-select-selection-placeholder"
            )
        ).to_have_text("Filter by Analyst")

    def test_positive_analyst_dropdown_options(
        self,
        analyst_pending,
    ):
        analysts = (
            analyst_pending.available_analysts()
        )

        assert analysts

        assert all(
            name.strip()
            for name in analysts
        )

    def test_positive_analyst_filter_records(
        self,
        analyst_pending,
    ):
        onboarding = analyst_pending

        record = onboarding.first_record()

        analyst = record["cells"][6]

        analysts = onboarding.available_analysts()

        assert analyst in analysts, (
            f"Record creator {analyst!r} "
            "is missing from analyst options"
        )

        onboarding.filter_by_analyst(
            analyst
        )

        records = onboarding.record_snapshots()

        assert records

        for result in records:
            assert result["cells"][6] == analyst

    def test_positive_analyst_filter_is_single_select(
        self,
        analyst_pending,
    ):
        onboarding = analyst_pending

        analysts = onboarding.available_analysts()
        options = onboarding.open_analyst_options()
        names = options.locator(".ant-select-item-option-content").all_inner_texts()
        analysts = [name for name in analysts if names.count(name) == 1]
        onboarding.page.keyboard.press("Escape")

        if len(analysts) < 2:
            pytest.skip(
                "Two analyst options are required"
            )

        onboarding.select_analyst(
            analysts[0]
        )

        onboarding.select_analyst(
            analysts[1]
        )

        selected = (
            onboarding.analyst_filter().locator(
                ".ant-select-selection-item"
            )
        )

        expect(selected).to_have_count(1)

        expect(selected).to_have_text(
            analysts[1]
        )

    def test_positive_clear_analyst_filter(
        self,
        analyst_pending,
    ):
        onboarding = analyst_pending

        record = onboarding.first_record()

        analyst = record["cells"][6]

        onboarding.filter_by_analyst(
            analyst
        )

        onboarding.clear_analyst()

        onboarding.wait_for_table(
            require_records=True
        )

        expect(
            onboarding.analyst_filter().locator(
                ".ant-select-selection-placeholder"
            )
        ).to_have_text("Filter by Analyst")

    def test_positive_combined_search_and_analyst_filter(
        self,
        analyst_pending,
    ):
        onboarding = analyst_pending

        record = onboarding.first_record()

        reference_id = record["id"]
        analyst = record["cells"][6]

        onboarding.filter_by_analyst(
            analyst
        )

        onboarding.search_reference(
            reference_id
        )

        records = onboarding.record_snapshots()

        assert len(records) == 1

        assert records[0]["id"] == reference_id

        assert (
            records[0]["cells"][6]
            == analyst
        )

    def test_negative_conflicting_search_and_analyst(
        self,
        analyst_pending,
    ):
        onboarding = analyst_pending

        record = onboarding.first_record()

        reference_id = record["id"]
        actual_analyst = record["cells"][6]

        analysts = onboarding.available_analysts()

        different_analysts = [
            analyst
            for analyst in analysts
            if analyst != actual_analyst
        ]

        if not different_analysts:
            pytest.skip(
                "A different analyst is required"
            )

        onboarding.search_reference(
            reference_id
        )

        onboarding.select_analyst(
            different_analysts[0]
        )

        onboarding.assert_empty_results()

    # ==========================================================
    # PAGINATION
    # ==========================================================

    def test_positive_pagination_controls(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        expect(
            onboarding.pagination
        ).to_be_visible()

        expect(
            onboarding.previous_page
        ).to_be_visible()

        expect(
            onboarding.next_page
        ).to_be_visible()

        expect(
            onboarding.page_size
        ).to_be_visible()

    def test_positive_first_page_selected(
        self,
        pending_onboarding,
    ):
        assert (
            pending_onboarding.current_page_number()
            == 1
        )

    def test_positive_next_previous_page_navigation(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        if not onboarding.has_next_page():
            pytest.skip(
                "Only one page of records exists"
            )

        first_page_ids = onboarding.row_ids()

        onboarding.go_next()

        assert (
            onboarding.current_page_number()
            == 2
        )

        assert onboarding.row_ids() != (
            first_page_ids
        )

        onboarding.go_previous()

        assert (
            onboarding.current_page_number()
            == 1
        )

        assert onboarding.row_ids() == (
            first_page_ids
        )

    def test_positive_page_number_navigation(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        if not onboarding.has_next_page():
            pytest.skip(
                "Multiple pages are required"
            )

        onboarding.go_to_page(2)

        assert (
            onboarding.current_page_number()
            == 2
        )

        onboarding.go_to_page(1)

        assert (
            onboarding.current_page_number()
            == 1
        )

    @pytest.mark.parametrize(
        "size",
        [10, 20, 50, 100],
    )
    def test_positive_page_size_selection(
        self,
        pending_onboarding,
        size,
    ):
        onboarding = pending_onboarding

        onboarding.change_page_size(size)

        expect(
            onboarding.page_size.locator(
                ".ant-select-selection-item"
            )
        ).to_have_text(
            f"{size} / page"
        )

        count = onboarding.rows.count()

        assert 0 < count <= size, (
            f"Page size: {size}; "
            f"Actual records: {count}"
        )

        if onboarding.has_next_page():
            assert count == size, (
                "Page contains fewer records "
                "than its selected page size"
            )

    def test_positive_search_resets_pagination(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        if not onboarding.has_next_page():
            pytest.skip(
                "Multiple pages are required"
            )

        record = onboarding.first_record()
        onboarding.go_next()
        assert onboarding.current_page_number() > 1

        onboarding.submit_search(record["id"])
        # Check pagination reset independently of row matching.
        expect(onboarding.active_page).to_have_text("1", timeout=30000)
        onboarding.wait_for_records_matching(column=0, value=record["id"], exact=True)
        assert onboarding.row_ids() == [record["id"]]

    def test_negative_previous_disabled_on_first_page(
        self,
        pending_onboarding,
    ):
        pending_onboarding.assert_previous_disabled()

    def test_negative_next_disabled_on_last_page(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        if not onboarding.record_snapshots():
            pytest.skip("BLOCKED: pending table has no records")
        onboarding.change_page_size(100)

        visited_pages = set()

        while onboarding.has_next_page():
            current = onboarding.current_page_number()

            assert current not in visited_pages, (
                "Pagination loop detected"
            )

            visited_pages.add(current)

            onboarding.go_next()

        onboarding.assert_next_disabled()

    def test_negative_duplicate_records_across_pages(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        if not onboarding.record_snapshots():
            pytest.skip("BLOCKED: pending table has no records")
        if not onboarding.has_next_page():
            pytest.skip("BLOCKED: multiple pending pages required for cross-page duplicate check")

        collected = set()
        visited_pages = set()

        while True:
            current = onboarding.current_page_number()

            assert current not in visited_pages

            visited_pages.add(current)

            ids = onboarding.row_ids()

            assert ids

            assert len(ids) == len(set(ids)), (
                "Duplicate IDs on the same page"
            )

            duplicates = collected.intersection(
                ids
            )

            assert not duplicates, (
                f"Duplicate IDs across pages: "
                f"{duplicates}"
            )

            collected.update(ids)

            if not onboarding.has_next_page():
                break

            onboarding.go_next()

        print(
            f"\nValidated {len(collected)} "
            "unique pending records"
        )

    # ==========================================================
    # REFERENCE ID NAVIGATION
    # ==========================================================

    @pytest.mark.parametrize(
        "kind",
        ["individual", "entity"],
    )
    def test_positive_reference_id_navigation(
        self,
        pending_onboarding,
        kind,
    ):
        onboarding = pending_onboarding

        if not onboarding.record_snapshots():
            pytest.skip("BLOCKED: pending table has no records")
        matching_record = None
        visited_pages = set()

        while True:
            current = onboarding.current_page_number()

            assert current not in visited_pages

            visited_pages.add(current)

            records = onboarding.record_snapshots()

            matching_record = next(
                (
                    record
                    for record in records
                    if record["cells"][2].casefold()
                    == kind
                ),
                None,
            )

            if matching_record:
                break

            if not onboarding.has_next_page():
                break

            onboarding.go_next()

        if not matching_record:
            pytest.skip(
                f"No pending {kind} record exists"
            )

        reference_id = matching_record["id"]

        onboarding.open_record(
            reference_id
        )

        assert (
            onboarding.current_client_id()
            == reference_id
        )

    def test_positive_return_from_pending_record(
        self,
        pending_onboarding,
    ):
        onboarding = pending_onboarding

        record = onboarding.first_record()

        onboarding.open_record(
            record["id"]
        )

        back = onboarding.page.locator(
            "main button.back-link"
        )

        expect(back).to_be_visible()

        back.click()

        onboarding.assert_loaded()

        onboarding.open_pending()

        onboarding.wait_for_table()
