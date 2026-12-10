from config.tenant_loader import tenant_text, tenant_data
import re
import uuid

from urllib.parse import urlsplit, parse_qs

from playwright.sync_api import Page, expect

from pages.mainOnboardingPage import MainOnboardingPage


class OnboardingCommonPage(MainOnboardingPage):

    PATH = tenant_text("/nolimit/app/onboarding")

    ACTIVE_CLASS = re.compile(r"\bactive\b")

    CLIENT_TYPES = ("individual", "entity")

    def __init__(self, page: Page):
        super().__init__(page)

        self.main = page.locator("main")

        self.onboarding_container = self.main.locator(
            ".onboarding-page"
        )

    # ==========================================================
    # NAVIGATION
    # ==========================================================

    @property
    def navigation_link(self):
        return self.page.locator(
            tenant_text('aside.sidebar a[href="/nolimit/app/onboarding"]')
        )

    @staticmethod
    def unique_name(kind="Client"):
        return (
            f"Automation {kind.title()} "
            f"{uuid.uuid4().hex[:12]}"
        )

    @classmethod
    def build_url(cls, base_url):
        parsed = urlsplit(base_url)

        return (
            f"{parsed.scheme}://"
            f"{parsed.netloc}{cls.PATH}"
        )

    def open_from_sidebar(self):
        expect(
            self.navigation_link
        ).to_be_visible(timeout=30000)

        expect(
            self.navigation_link
        ).to_be_enabled()

        self.navigation_link.click()

        self.assert_loaded()

    def open_directly(self, base_url):
        self.page.goto(
            self.build_url(base_url),
            wait_until="domcontentloaded",
        )

        self.assert_loaded()

    # ==========================================================
    # PAGE VALIDATION
    # ==========================================================

    def assert_loaded(self):
        expect(self.page).to_have_url(
            re.compile(
                rf"{re.escape(self.PATH)}/?(?:\?.*)?$"
            ),
            timeout=30000,
        )

        expect(
            self.onboarding_container
        ).to_be_visible(timeout=30000)

        expect(self.heading).to_be_visible()

        expect(self.description).to_be_visible()

        expect(self.new_tab).to_be_visible()

        expect(self.pending_tab).to_be_visible()

    # ==========================================================
    # ONBOARDING TABS
    # ==========================================================

    def assert_active_tab(self, tab):

        if tab == "new":
            selected = self.new_tab
            inactive = self.pending_tab

        elif tab == "pending":
            selected = self.pending_tab
            inactive = self.new_tab

        else:
            raise ValueError(
                f"Unsupported onboarding tab: {tab}"
            )

        expect(selected).to_have_class(
            self.ACTIVE_CLASS
        )

        expect(inactive).not_to_have_class(
            self.ACTIVE_CLASS
        )

        expect(
            self.onboarding_container.locator(
                ".tab-z-option.active"
            )
        ).to_have_count(1)

    def open_new(self):
        expect(self.new_tab).to_be_visible()

        classes = (
            self.new_tab.get_attribute("class") or ""
        )

        if not self.ACTIVE_CLASS.search(classes):
            self.new_tab.click()

        self.assert_active_tab("new")

        expect(self.name).to_be_visible()

    def open_pending(self):
        expect(self.pending_tab).to_be_visible()

        classes = (
            self.pending_tab.get_attribute("class") or ""
        )

        if not self.ACTIVE_CLASS.search(classes):
            self.pending_tab.click()

        self.assert_active_tab("pending")

        expect(self.search).to_be_visible()

    # ==========================================================
    # CLIENT TYPES
    # ==========================================================

    def client_card(self, kind):

        if kind == "individual":
            return self.individual

        if kind == "entity":
            return self.entity

        raise ValueError(
            f"Unsupported client type: {kind}"
        )

    # ==========================================================
    # CLIENT INFORMATION
    # ==========================================================

    def current_client_id(self):
        parsed = urlsplit(self.page.url)

        query = parse_qs(parsed.query)

        return query.get("client", [""])[0]

    def current_step(self):
        parsed = urlsplit(self.page.url)

        query = parse_qs(parsed.query)

        return query.get("step", [""])[0]

    # ==========================================================
    # PROCESS NAVIGATION
    # ==========================================================

    def assert_process_navigation(
        self,
        kind,
        expected_step=None,
        reference_id=None,
    ):

        if kind not in self.CLIENT_TYPES:
            raise ValueError(
                f"Unsupported client type: {kind}"
            )

        expected_path = (
            f"{self.PATH}/{kind}/process"
        )

        def valid_url(url):
            parsed = urlsplit(str(url))

            query = parse_qs(parsed.query)

            actual_id = query.get(
                "client", [""]
            )[0]

            actual_step = query.get(
                "step", [""]
            )[0]

            return (
                parsed.path.rstrip("/") == expected_path
                and bool(actual_id)
                and (
                    reference_id is None
                    or actual_id == reference_id
                )
                and (
                    expected_step is None
                    or actual_step == expected_step
                )
            )

        self.page.wait_for_url(
            valid_url,
            timeout=30000,
        )

        if kind == "individual":
            expected_heading = "Individual Onboarding"

        else:
            expected_heading = "Onboarding Entity"

        expect(
            self.page.get_by_role(
                "heading",
                name=expected_heading,
                exact=True,
            )
        ).to_be_visible(timeout=30000)

        assert self.current_client_id(), (
            "Client ID is missing from onboarding URL"
        )

    # ==========================================================
    # LOGIN PAGE VALIDATION
    # ==========================================================

    def assert_login_page_loaded(self):

        expect(self.page).to_have_url(
            re.compile(
                tenant_text(r".*/nolimit/login/?(?:\?.*)?$")
            ),
            timeout=30000,
        )

        expect(
            self.page.get_by_role(
                "heading",
                name="Log in",
                exact=True,
            )
        ).to_be_visible(timeout=30000)

        expect(
            self.page.get_by_placeholder(
                "Enter email address"
            )
        ).to_be_visible()

        expect(
            self.page.get_by_placeholder(
                "Enter password"
            )
        ).to_be_visible()

        expect(
            self.page.get_by_role(
                "button",
                name="Login",
                exact=True,
            )
        ).to_be_visible()

        expect(
            self.onboarding_container
        ).to_be_hidden()

        expect(
            self.navigation_link
        ).to_be_hidden()

    # ==========================================================
    # LOGOUT
    # ==========================================================

    def logout(self):

        logout_button = self.page.get_by_title(
            "Logout",
            exact=True,
        )

        expect(
            logout_button
        ).to_be_visible(timeout=30000)

        expect(
            logout_button
        ).to_be_enabled()

        logout_button.click()

        dialog = self.page.get_by_role(
            "dialog",
            name="Confirm Logout",
        )

        expect(dialog).to_be_visible()

        confirm_button = dialog.get_by_role(
            "button",
            name="Yes, Logout",
            exact=True,
        )

        expect(confirm_button).to_be_visible()

        expect(confirm_button).to_be_enabled()

        # Register the response listener before clicking
        # the logout confirmation button.

        with self.page.expect_response(
            lambda response: (
                urlsplit(response.url).path.rstrip("/")
                == "/api/v1/auth/logout"
                and response.request.method == "POST"
            ),
            timeout=30000,
        ) as logout_response:

            confirm_button.click()

        response = logout_response.value

        assert response.ok, (
            "Logout API failed. "
            f"HTTP status: {response.status}"
        )

        response.finished()

        print(
            f"\nLogout API completed successfully: "
            f"HTTP {response.status}"
        )

        # Verify the Login page only after the logout
        # API has returned a successful response.

        self.assert_login_page_loaded()