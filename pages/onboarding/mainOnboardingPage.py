from config.tenant_loader import tenant_text, tenant_data
import re

from playwright.sync_api import expect

from pages.onboarding.onboardingCommonPage import (
    OnboardingCommonPage,
)


ROLES = [
    "Seller",
    "Buyer",
    "Lessor",
    "Lessee",
    "Director",
    "Trustee",
    "Beneficial Owner",
    "Solicitor / Power of Attorney",
    "Other",
]


class MainOnboardingPage(OnboardingCommonPage):

    DESCRIPTION = (
        "Begin onboarding by choosing "
        "the appropriate client type below."
    )

    CARD_DESCRIPTIONS = {
        "individual": (
            "Select this path to onboard an individual "
            "client. You will be guided to enter personal "
            "data, upload identity documentation, and "
            "complete mandatory KYC requirements."
        ),
        "entity": (
            "Select this path to onboard a business "
            "entity. You will be guided to enter company "
            "details, upload supporting documents, and "
            "complete mandatory KYC and compliance "
            "requirements."
        ),
    }

    CARD_ICONS = {
        "individual": "fa-user-plus",
        "entity": "fa-building",
    }

    ROLES = ROLES

    EXISTING_CLIENT_TIMEOUT = 30000

    def __init__(self, page):
        super().__init__(page)

        self.client_name_label = (
            self.onboarding_container.get_by_text(
                "Client Name",
                exact=True,
            )
        )

        self.client_type_heading = (
            self.onboarding_container.get_by_role(
                "heading",
                name="Select Client Type",
                exact=True,
            )
        )

        self.client_cards = (
            self.onboarding_container.locator(
                ".onboarding-select-card"
            )
        )

        self.active_cards = (
            self.onboarding_container.locator(
                ".onboarding-select-card.active"
            )
        )

        self.role_options = self.page.locator(
            ".ant-select-dropdown:visible "
            ".ant-select-item-option"
        )

        self.selected_role = (
            self.onboarding_container.locator(
                ".ant-select-selection-item:visible"
            )
        )

    # ==========================================================
    # CLIENT NAME
    # ==========================================================

    def enter_client_name(self, value):

        expect(self.name).to_be_visible()

        expect(self.name).to_be_editable()

        self.name.fill(value)

    def clear_client_name(self):

        self.name.clear()

        expect(self.name).to_have_value("")

    def assert_name_required(
        self,
        *,
        after_proceed=False,
    ):

        expect(
            self.name_required_notification()
        ).to_be_visible(timeout=10000)

        if not after_proceed:
            expect(
                self.active_cards
            ).to_have_count(0)

        self.assert_loaded()

    # ==========================================================
    # CLIENT CARDS
    # ==========================================================

    def assert_card_details(self, kind):

        card = self.client_card(kind)

        expect(card).to_be_visible()

        expect(
            card.get_by_role(
                "heading",
                name=f"Onboard {kind.title()}",
                exact=True,
            )
        ).to_be_visible()

        expect(
            card.locator(
                f"i.{self.CARD_ICONS[kind]}"
            )
        ).to_be_visible()

        expect(card.locator("p")).to_have_text(
            self.CARD_DESCRIPTIONS[kind]
        )

    def select_client_type(self, kind):

        card = self.client_card(kind)

        card.click()

        expect(card).to_have_class(
            self.ACTIVE_CLASS
        )

        expect(
            self.active_cards
        ).to_have_count(1)

    def choose_client(self, kind, name):

        self.enter_client_name(name)

        self.select_client_type(kind)

    def assert_selected_client_type(self, kind):

        selected = self.client_card(kind)

        other_kind = (
            "entity"
            if kind == "individual"
            else "individual"
        )

        expect(selected).to_have_class(
            self.ACTIVE_CLASS
        )

        expect(
            self.client_card(other_kind)
        ).not_to_have_class(
            self.ACTIVE_CLASS
        )

        expect(
            self.active_cards
        ).to_have_count(1)

    # ==========================================================
    # CLIENT ROLE
    # ==========================================================

    def assert_role_controls(self, kind):

        expect(
            self.client_role_label(kind)
        ).to_be_visible()

        dropdown = self.role_dropdown(kind)

        expect(dropdown).to_be_visible()

        placeholder = (
            "Select client role"
            if kind == "individual"
            else "Select customer role"
        )

        expect(
            dropdown.locator(
                ".ant-select-selection-placeholder"
            )
        ).to_have_text(placeholder)

        expect(self.proceed).to_be_visible()

    def assert_all_role_options(self, kind):

        self.role_dropdown(kind).click()

        expect(
            self.role_options.first
        ).to_be_visible()

        expect(
            self.role_options.locator(
                ".ant-select-item-option-content"
            )
        ).to_have_text(ROLES)

        self.page.keyboard.press("Escape")

    def select_role(self, kind, role):

        if role not in ROLES:
            raise ValueError(
                f"Unsupported client role: {role}"
            )

        super().select_role(kind, role)

        expect(
            self.selected_role
        ).to_have_text(role)

        expect(
            self.proceed
        ).to_be_enabled()

    # ==========================================================
    # CLIENT CREATION
    # ==========================================================

    def create_client(
        self,
        kind,
        name,
        role="Seller",
    ):

        self.choose_client(kind, name)

        if role is not None:

            self.select_role(kind, role)

        else:

            assert kind == "entity", (
                "Individual role is mandatory"
            )

            expect(
                self.selected_role
            ).to_have_count(0)

        expect(self.proceed).to_be_enabled()

        self.proceed.click()

        expect(
            self.page.get_by_text(
                "Client created successfully",
                exact=True,
            )
        ).to_be_visible(timeout=30000)

        self.assert_started(kind)

        return self.current_client_id()

    # ==========================================================
    # ONBOARDING PROCESS VALIDATION
    # ==========================================================

    def assert_started(self, kind):

        if kind == "individual":

            expect(self.page).to_have_url(
                re.compile(
                    tenant_text(r"/nolimit/app/onboarding/"
                    r"individual/process(?:[/?]|$)")
                ),
                timeout=30000,
            )

            expect(
                self.page.get_by_role(
                    "heading",
                    name="Individual Onboarding",
                    exact=True,
                )
            ).to_be_visible(timeout=30000)

            expect(
                self.page.get_by_text(
                    "Live Photo",
                    exact=True,
                )
            ).to_be_visible()

            expect(
                self.page.get_by_text(
                    "Tap To Take A Photo",
                    exact=True,
                )
            ).to_be_visible()

            expect(
                self.page.get_by_text(
                    "Type of Document",
                    exact=True,
                )
            ).to_be_visible()

        else:

            self.assert_process_navigation(
                kind,
                expected_step="documents",
            )

        expect(
            self.consent
        ).to_be_hidden()

    # ==========================================================
    # EXISTING CLIENT FLOW
    # ==========================================================

    def start_existing_flow(
        self,
        kind,
        name,
    ):

        # Override the legacy method that waited
        # only five seconds for the popup.

        self.choose_client(kind, name)

        self.select_role(kind, "Seller")

        expect(self.proceed).to_be_visible()

        expect(self.proceed).to_be_enabled()

        self.proceed.click()

        # Wait for the existing-client lookup to finish
        # and the popup to become visible.
        #
        # Do not retry Proceed automatically because
        # this could create duplicate client records.

        try:

            expect(
                self.existing
            ).to_be_visible(
                timeout=self.EXISTING_CLIENT_TIMEOUT
            )

        except AssertionError as error:

            raise AssertionError(
                "Existing Client Information popup "
                "did not appear within "
                f"{self.EXISTING_CLIENT_TIMEOUT / 1000:.0f} "
                "seconds. "
                f"Client type: {kind}. "
                f"Current URL: {self.page.url}. "
                "Check the duplicate-client API request "
                "and application response in the "
                "Playwright trace."
            ) from error

        expect(
            self.existing_title()
        ).to_have_text(
            "Existing Client Information"
        )

        expect(
            self.existing_okay()
        ).to_be_visible()

        expect(
            self.existing_okay()
        ).to_be_enabled()

        expect(
            self.existing_close()
        ).to_be_visible()

        print(
            f"\nExisting Client Information popup "
            f"loaded successfully for {kind}"
        )

    # ==========================================================
    # EXISTING CLIENT INFORMATION
    # ==========================================================

    def assert_existing_client_content(
        self,
        expected_name=None,
        expected_document=None,
    ):

        expect(
            self.existing
        ).to_be_visible(
            timeout=self.EXISTING_CLIENT_TIMEOUT
        )

        expect(
            self.existing_title()
        ).to_have_text(
            "Existing Client Information"
        )

        expect(
            self.existing.get_by_text(
                "A client with this name already exists. "
                "You can continue onboarding this client.",
                exact=True,
            )
        ).to_be_visible()

        expect(
            self.existing.get_by_text(
                "Previous Client Name",
                exact=True,
            )
        ).to_be_visible()

        expect(
            self.existing.get_by_text(
                "Document Number",
                exact=True,
            )
        ).to_be_visible()

        previous_name = self.existing_value(
            "Previous Client Name"
        )

        document_number = self.existing_value(
            "Document Number"
        )

        expect(
            previous_name
        ).not_to_be_empty()

        expect(
            document_number
        ).not_to_be_empty()

        if expected_name:

            expect(
                previous_name
            ).to_have_text(expected_name)

        if expected_document:

            expect(
                document_number
            ).to_have_text(expected_document)

        expect(
            self.existing_okay()
        ).to_be_enabled()

        expect(
            self.existing_close()
        ).to_be_visible()

    # ==========================================================
    # EXISTING CLIENT OKAY
    # ==========================================================

    def acknowledge_existing_client(self):

        expect(
            self.existing
        ).to_be_visible(
            timeout=self.EXISTING_CLIENT_TIMEOUT
        )

        okay_button = self.existing_okay()

        expect(okay_button).to_be_visible()

        expect(okay_button).to_be_enabled()

        okay_button.click()

        expect(
            self.existing
        ).to_be_hidden(timeout=30000)

        expect(
            self.consent
        ).to_be_hidden()

    # ==========================================================
    # EXISTING CLIENT CLOSE
    # ==========================================================

    def close_existing_client(self):

        expect(
            self.existing
        ).to_be_visible(
            timeout=self.EXISTING_CLIENT_TIMEOUT
        )

        close_button = self.existing_close()

        expect(close_button).to_be_visible()

        expect(close_button).to_be_enabled()

        close_button.click()

        expect(
            self.existing
        ).to_be_hidden(timeout=30000)

        expect(
            self.consent
        ).to_be_hidden()

    # ==========================================================
    # APPEARANCE
    # ==========================================================

    @staticmethod
    def assert_above(upper, lower):

        expect(upper).to_be_visible()

        expect(lower).to_be_visible()

        upper_box = upper.bounding_box()

        lower_box = lower.bounding_box()

        assert upper_box and lower_box

        assert upper_box["y"] < lower_box["y"], (
            "Elements are not in the expected order"
        )

    @staticmethod
    def assert_close_button_position(
        modal,
        close,
    ):

        expect(modal).to_be_visible()

        expect(close).to_be_visible()

        modal_box = modal.bounding_box()

        close_box = close.bounding_box()

        assert modal_box and close_box

        assert (
            close_box["x"]
            > modal_box["x"] + modal_box["width"] / 2
        ), "Close button is not on the right"

        assert (
            close_box["y"]
            < modal_box["y"] + modal_box["height"] / 3
        ), "Close button is not near the top"