from config.tenant_loader import tenant_text, tenant_data

import os
import re

import pytest
from playwright.sync_api import expect

from pages.onboarding.mainOnboardingPage import (
    MainOnboardingPage,
    ROLES,
)


@pytest.mark.ui
class TestMainOnboarding:

    # ==========================================================
    # GENERAL PAGE UI
    # ==========================================================

    def test_positive_onboarding_page_loaded(
        self,
        main_onboarding,
    ):
        main_onboarding.assert_loaded()

    def test_positive_heading_and_description(
        self,
        main_onboarding,
    ):
        expect(
            main_onboarding.heading
        ).to_have_text("Onboarding")

        expect(
            main_onboarding.description
        ).to_have_text(
            main_onboarding.DESCRIPTION
        )

    def test_positive_onboarding_tabs_and_icons(
        self,
        main_onboarding,
    ):
        expect(
            main_onboarding.new_tab
        ).to_be_visible()

        expect(
            main_onboarding.pending_tab
        ).to_be_visible()

        expect(
            main_onboarding.new_tab.locator(
                "i.fa-sparkles"
            )
        ).to_be_visible()

        expect(
            main_onboarding.pending_tab.locator(
                "i.fa-pause-circle"
            )
        ).to_be_visible()

    def test_positive_new_onboarding_default_active(
        self,
        authenticated_onboarding_page,
    ):
        onboarding = MainOnboardingPage(
            authenticated_onboarding_page
        )

        onboarding.open_from_sidebar()

        onboarding.assert_active_tab("new")

    def test_positive_main_page_element_order(
        self,
        main_onboarding,
    ):
        onboarding = main_onboarding

        onboarding.assert_above(
            onboarding.heading,
            onboarding.new_tab,
        )

        onboarding.assert_above(
            onboarding.new_tab,
            onboarding.client_name_label,
        )

        onboarding.assert_above(
            onboarding.client_name_label,
            onboarding.name,
        )

        onboarding.assert_above(
            onboarding.name,
            onboarding.client_type_heading,
        )

        onboarding.assert_above(
            onboarding.client_type_heading,
            onboarding.individual,
        )

    def test_positive_switch_between_onboarding_tabs(
        self,
        main_onboarding,
    ):
        onboarding = main_onboarding

        onboarding.open_pending()

        onboarding.assert_active_tab("pending")

        expect(onboarding.search).to_be_visible()

        onboarding.open_new()

        onboarding.assert_active_tab("new")

        expect(onboarding.name).to_be_visible()

    def test_positive_active_tab_appearance(
        self,
        main_onboarding,
    ):
        onboarding = main_onboarding

        active = onboarding.computed_appearance(
            onboarding.new_tab
        )

        inactive = onboarding.computed_appearance(
            onboarding.pending_tab
        )

        assert active != inactive, (
            "Active and inactive tabs have "
            "identical appearance"
        )

    def test_negative_multiple_active_tabs(
        self,
        main_onboarding,
    ):
        main_onboarding.assert_active_tab("new")

        main_onboarding.open_pending()

        main_onboarding.assert_active_tab("pending")

    # ==========================================================
    # CLIENT NAME INPUT
    # ==========================================================

    def test_positive_client_name_input(
        self,
        main_onboarding,
    ):
        expect(
            main_onboarding.client_name_label
        ).to_be_visible()

        expect(
            main_onboarding.name
        ).to_be_visible()

        expect(
            main_onboarding.name
        ).to_be_editable()

        expect(
            main_onboarding.name
        ).to_have_attribute(
            "placeholder",
            "Enter client name",
        )

        expect(
            main_onboarding.name
        ).to_have_value("")

    @pytest.mark.parametrize(
        "name",
        [
            "John Smith",
            "Anne-Marie",
            "O'Connor",
            "José García",
            "山田 太郎",
            "Test Company 123 Pty Ltd",
            "Test A1 !@#",
        ],
    )
    def test_positive_client_name_text_entry(
        self,
        main_onboarding,
        name,
    ):
        main_onboarding.enter_client_name(name)

        expect(
            main_onboarding.name
        ).to_have_value(name)

    def test_positive_edit_and_clear_client_name(
        self,
        main_onboarding,
    ):
        onboarding = main_onboarding

        onboarding.enter_client_name(
            "Automation First Name"
        )

        expect(onboarding.name).to_have_value(
            "Automation First Name"
        )

        onboarding.enter_client_name(
            "Automation Updated Name"
        )

        expect(onboarding.name).to_have_value(
            "Automation Updated Name"
        )

        onboarding.clear_client_name()

    def test_negative_empty_client_name(
        self,
        main_onboarding,
        client_type,
    ):
        onboarding = main_onboarding

        onboarding.clear_client_name()

        onboarding.client_card(
            client_type
        ).click()

        onboarding.assert_name_required()

    def test_negative_whitespace_only_client_name(
        self,
        main_onboarding,
        client_type,
    ):
        onboarding = main_onboarding

        onboarding.choose_client(client_type, "   ")
        onboarding.select_role(client_type, "Seller")
        onboarding.proceed.click()
        onboarding.assert_name_required(after_proceed=True)

    # ==========================================================
    # CLIENT TYPE SELECTION
    # ==========================================================

    def test_positive_client_type_heading_and_count(
        self,
        main_onboarding,
    ):
        expect(
            main_onboarding.client_type_heading
        ).to_have_text("Select Client Type")

        expect(
            main_onboarding.client_cards
        ).to_have_count(2)

    def test_positive_client_card_details(
        self,
        main_onboarding,
        client_type,
    ):
        main_onboarding.assert_card_details(
            client_type
        )

    def test_positive_client_card_selection(
        self,
        main_onboarding,
        client_type,
    ):
        onboarding = main_onboarding

        onboarding.choose_client(
            client_type,
            onboarding.unique_name(client_type),
        )

        onboarding.assert_selected_client_type(
            client_type
        )

    def test_positive_selected_card_appearance(
        self,
        main_onboarding,
        client_type,
    ):
        onboarding = main_onboarding

        card = onboarding.client_card(
            client_type
        )

        before = onboarding.computed_appearance(
            card
        )

        onboarding.choose_client(
            client_type,
            onboarding.unique_name(client_type),
        )

        after = onboarding.computed_appearance(
            card
        )

        assert before != after, (
            "Selecting a client card did not "
            "change its appearance"
        )

    def test_positive_switch_client_type(
        self,
        main_onboarding,
        client_type,
    ):
        onboarding = main_onboarding

        other_type = (
            "entity"
            if client_type == "individual"
            else "individual"
        )

        name = onboarding.unique_name("Switch")

        onboarding.choose_client(
            client_type,
            name,
        )

        onboarding.select_client_type(
            other_type
        )

        onboarding.assert_selected_client_type(
            other_type
        )

        expect(onboarding.name).to_have_value(
            name
        )

    def test_negative_multiple_selected_client_types(
        self,
        main_onboarding,
    ):
        onboarding = main_onboarding

        onboarding.choose_client(
            "individual",
            onboarding.unique_name(),
        )

        onboarding.select_client_type("entity")

        expect(
            onboarding.active_cards
        ).to_have_count(1)

        onboarding.select_client_type(
            "individual"
        )

        expect(
            onboarding.active_cards
        ).to_have_count(1)

    # ==========================================================
    # CLIENT ROLE
    # ==========================================================

    def test_positive_role_controls(
        self,
        main_onboarding,
        client_type,
    ):
        onboarding = main_onboarding

        onboarding.choose_client(
            client_type,
            onboarding.unique_name(client_type),
        )

        onboarding.assert_role_controls(
            client_type
        )

    def test_positive_role_control_position(
        self,
        main_onboarding,
        client_type,
    ):
        onboarding = main_onboarding

        onboarding.choose_client(
            client_type,
            onboarding.unique_name(client_type),
        )

        onboarding.assert_above(
            onboarding.client_role_label(
                client_type
            ),
            onboarding.role_dropdown(
                client_type
            ),
        )

        onboarding.assert_above(
            onboarding.role_dropdown(
                client_type
            ),
            onboarding.proceed,
        )

    def test_positive_all_client_role_options(
        self,
        main_onboarding,
        client_type,
    ):
        onboarding = main_onboarding

        onboarding.choose_client(
            client_type,
            onboarding.unique_name(client_type),
        )

        onboarding.assert_all_role_options(
            client_type
        )

    @pytest.mark.parametrize("role", ROLES)
    def test_positive_role_selection_enables_proceed(
        self,
        main_onboarding,
        client_type,
        role,
    ):
        onboarding = main_onboarding

        onboarding.choose_client(
            client_type,
            onboarding.unique_name(client_type),
        )

        onboarding.select_role(
            client_type,
            role,
        )

        expect(
            onboarding.selected_role
        ).to_have_text(role)

        expect(
            onboarding.proceed
        ).to_be_enabled()

    def test_negative_individual_proceed_without_role(self, main_onboarding):
        onboarding = main_onboarding
        onboarding.choose_client("individual", onboarding.unique_name("individual"))
        onboarding.assert_proceed_disabled_before_role("individual")

    def test_positive_entity_proceed_without_role(self, main_onboarding):
        onboarding = main_onboarding
        reference_id = onboarding.create_client("entity", onboarding.unique_name("entity"), role=None)
        assert re.fullmatch(r"SENTINEL[A-Za-z0-9]+", reference_id)

    def test_positive_individual_opens_verification(self, main_onboarding):
        onboarding = main_onboarding
        onboarding.create_client("individual", onboarding.unique_name("individual"))

    def test_positive_entity_create_and_verify_pending_record(self, main_onboarding):
        from pages.onboarding.pendingOnboardingPage import PendingOnboardingPage
        onboarding = main_onboarding
        name = onboarding.unique_name("entity")
        reference_id = onboarding.create_client("entity", name)
        assert re.fullmatch(r"SENTINEL[A-Za-z0-9]+", reference_id)
        pending = PendingOnboardingPage(onboarding.page)
        pending.open_from_sidebar()
        pending.open_pending()
        pending.search_reference(reference_id)
        record = pending.first_record()
        assert record["id"] == reference_id
        assert record["cells"][1] == name
        assert record["cells"][2].casefold() == "entity"
        from config.runtime_registry import remember
        remember("pending_entity", reference_id, created=True)

    def test_positive_other_role_requires_no_extra_input(self, main_onboarding, client_type):
        onboarding = main_onboarding
        onboarding.choose_client(client_type, onboarding.unique_name(client_type))
        inputs = onboarding.onboarding_container.locator("input:visible")
        before = inputs.count()
        onboarding.select_role(client_type, "Other")
        expect(inputs).to_have_count(before)
        expect(onboarding.proceed).to_be_enabled()

    def test_negative_unsubmitted_client_not_in_pending(self, main_onboarding, client_type):
        from pages.onboarding.pendingOnboardingPage import PendingOnboardingPage
        onboarding = main_onboarding
        name = onboarding.unique_name(client_type)
        onboarding.choose_client(client_type, name)
        onboarding.select_role(client_type, "Seller")
        pending = PendingOnboardingPage(onboarding.page)
        pending.open_pending()
        pending.submit_search(name)
        pending.assert_empty_results()

    # ==========================================================
    # EXISTING CLIENT INFORMATION
    # ==========================================================

    def test_positive_existing_client_popup_content(
        self,
        main_onboarding,
        client_type,
        existing_client_name,
    ):
        onboarding = main_onboarding

        onboarding.start_existing_flow(
            client_type,
            existing_client_name,
        )

        document_env = (
            "EXISTING_INDIVIDUAL_DOCUMENT"
            if client_type == "individual"
            else "EXISTING_ENTITY_DOCUMENT"
        )

        onboarding.assert_existing_client_content(
            expected_name=existing_client_name,
            expected_document=os.getenv(
                document_env
            ),
        )

        onboarding.acknowledge_existing_client()
        onboarding.assert_started(client_type)


    def test_positive_existing_client_okay(
        self,
        main_onboarding,
        client_type,
        existing_client_name,
    ):
        onboarding = main_onboarding

        onboarding.start_existing_flow(
            client_type,
            existing_client_name,
        )

        onboarding.acknowledge_existing_client()
        onboarding.assert_started(client_type)



    def test_positive_existing_client_close(
        self,
        main_onboarding,
        client_type,
        existing_client_name,
    ):
        onboarding = main_onboarding

        onboarding.start_existing_flow(
            client_type,
            existing_client_name,
        )

        onboarding.assert_close_button_position(
            onboarding.existing,
            onboarding.existing_close(),
        )

        onboarding.close_existing_client()
        onboarding.assert_started(client_type)


    # ==========================================================
    # REFRESH AND SECURITY
    # ==========================================================

    def test_positive_onboarding_page_refresh(
        self,
        main_onboarding,
    ):
        main_onboarding.page.reload(
            wait_until="domcontentloaded"
        )

        main_onboarding.assert_loaded()

    def test_negative_direct_access_without_login(
        self,
        page,
        base_url,
    ):
        page.goto(
            MainOnboardingPage.build_url(
                base_url
            )
        )

        expect(page).to_have_url(
            re.compile(
                tenant_text(r".*/nolimit/login/?(?:\?.*)?$")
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

    def test_negative_onboarding_access_after_logout(
        self,
        main_onboarding,
        base_url,
    ):
        onboarding = main_onboarding

        onboarding.logout()
        expect(onboarding.page.get_by_role("heading", name="Log in", exact=True)).to_be_visible(timeout=30000)
        expect(onboarding.page.get_by_placeholder("Enter email address")).to_be_visible()
        expect(onboarding.page.get_by_placeholder("Enter password")).to_be_visible()
        expect(onboarding.page.get_by_role("button", name="Login", exact=True)).to_be_visible()

        onboarding.page.goto(
            onboarding.build_url(base_url)
        )

        expect(
            onboarding.page
        ).to_have_url(
            re.compile(
                tenant_text(r".*/nolimit/login/?(?:\?.*)?$")
            ),
            timeout=30000,
        )

        expect(
            onboarding.heading
        ).to_be_hidden()

        expect(onboarding.page.get_by_role("heading", name="Log in", exact=True)).to_be_visible()
        expect(onboarding.onboarding_container).to_be_hidden()
