from config.tenant_loader import tenant_text, tenant_data
import os
import re

import pytest

from playwright.sync_api import Page, expect

from pages.login.loginPage import LoginPage
from pages.sidebar.sidebarPage import SidebarPage


MAIN_MODULES = list(SidebarPage.MAIN_MODULES.keys())

SETTINGS_MODULES = list(SidebarPage.SETTINGS_MODULES.keys())

ALL_MODULES = list(SidebarPage.ALL_MODULES.keys())


@pytest.mark.ui
class TestSidebar:
    @pytest.fixture(autouse=True)
    def setup_sidebar(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

        test_email = os.getenv("TEST_EMAIL")
        test_password = os.getenv("TEST_PASSWORD")

        assert test_email, (
            "Please set TEST_EMAIL."
        )

        assert test_password, (
            "Please set TEST_PASSWORD."
        )

        login = LoginPage(page)

        login.open(base_url)
        login.enter_email(test_email)
        login.enter_password(test_password)
        login.click_login()

        expect(page).to_have_url(
            re.compile(tenant_text(r".*/nolimit/app/home/?$")),
            timeout=60000,
        )

        self.sidebar = SidebarPage(page)

        expect(page.get_by_role("heading", name="Welcome", exact=True)).to_be_visible(timeout=30000)
        self.sidebar.assert_sidebar_visible()
        self.sidebar.expand_sidebar()

    def test_positive_sidebar_structure(self):
        self.sidebar.assert_sidebar_visible()
        expect(self.sidebar.sidebar_inner).to_be_visible()
        expect(self.sidebar.sidebar_menu).to_be_visible()
        expect(self.sidebar.toggle_button).to_be_enabled()

    def test_positive_sidebar_branding(self):
        self.sidebar.assert_logo_visible()
        expect(self.sidebar.sentinel_label).to_be_visible()
        expect(self.sidebar.sentinel_label).to_have_text("SENTINEL")
        expect(self.sidebar.sidebar_footer).to_be_visible()
        expect(self.sidebar.sidebar_footer).to_have_text("Powered by NorthLark")

    def test_positive_main_menu_order(self):
        expect(self.sidebar.main_items).to_have_count(8)
        expect(self.sidebar.main_links).to_have_count(7)
        self.sidebar.assert_main_menu_order()
        for module in MAIN_MODULES:
            self.sidebar.assert_module_icon(module)
            self.sidebar.assert_module_href(module)
            expect(self.sidebar.module_label(module)).to_be_visible()

    @pytest.mark.parametrize("module", MAIN_MODULES)
    def test_positive_main_navigation(self, module):
        self.sidebar.navigate_to(module)
        self.sidebar.assert_correct_active_state(module)
        self.sidebar.assert_active_icon_style(module)
        self.sidebar.assert_active_text_style(module)

    @pytest.mark.parametrize("module", SETTINGS_MODULES)
    def test_positive_settings_navigation(self, module):
        self.sidebar.navigate_to(module)
        self.sidebar.assert_correct_active_state(module)
        self.sidebar.assert_module_icon(module)
        self.sidebar.assert_active_icon_style(module)
        self.sidebar.assert_active_text_style(module)

    def test_positive_home_active_after_login(self):
        self.sidebar.assert_correct_active_state("Home")

    def test_positive_active_inactive_appearance(self):
        self.sidebar.navigate_to("Dashboard")
        self.sidebar.assert_active_inactive_colours("Dashboard")
        self.sidebar.assert_inactive_icon_style("Home")
        self.sidebar.assert_inactive_text_style("Home")

    def test_positive_previous_module_deactivated(self):
        self.sidebar.navigate_to("Onboarding")
        self.sidebar.navigate_to("Profiles")
        self.sidebar.assert_correct_active_state("Profiles")
        self.sidebar.assert_module_inactive("Onboarding")

    def test_positive_collapse_sidebar(self):
        original_url = self.page.url
        width = self.sidebar.sidebar_width()
        self.sidebar.collapse_sidebar()
        self.sidebar.assert_sidebar_collapsed()
        self.sidebar.assert_collapsed_labels()
        self.page.wait_for_function("w => document.querySelector('aside.sidebar').getBoundingClientRect().width < w", arg=width)
        expect(self.page).to_have_url(original_url)
        self.sidebar.assert_correct_active_state("Home")

    def test_positive_expand_sidebar(self):
        original_url = self.page.url
        expanded_width = self.sidebar.sidebar_width()
        self.sidebar.collapse_sidebar()
        # The class changes before the sidebar's width transition starts.
        self.page.wait_for_function(
            "w => document.querySelector('aside.sidebar').getBoundingClientRect().width < w",
            arg=expanded_width,
        )
        collapsed_width = self.sidebar.sidebar_width()
        self.sidebar.expand_sidebar()
        self.page.wait_for_function(
            "w => document.querySelector('aside.sidebar').getBoundingClientRect().width > w",
            arg=collapsed_width,
        )
        self.sidebar.assert_sidebar_expanded()
        expect(self.page).to_have_url(original_url)
        for module in MAIN_MODULES:
            expect(self.sidebar.module_label(module)).to_be_visible()
        expect(self.sidebar.sidebar_footer).to_be_visible()
        expect(self.sidebar.sentinel_label).to_be_visible()

    def test_positive_collapsed_icons_and_branding(self):
        self.sidebar.collapse_sidebar()
        self.sidebar.assert_logo_visible()
        for module in MAIN_MODULES:
            self.sidebar.assert_module_icon(module)
        expect(self.sidebar.settings_icon).to_be_visible()

    def test_positive_repeated_toggle_preserves_active_module(self):
        self.sidebar.navigate_to("Profiles")
        for _ in range(3):
            self.sidebar.collapse_sidebar()
            self.sidebar.assert_correct_active_state("Profiles")
            self.sidebar.expand_sidebar()
            self.sidebar.assert_correct_active_state("Profiles")

    def test_positive_collapsed_main_navigation(self):
        self.sidebar.collapse_sidebar()
        for module in MAIN_MODULES:
            self.sidebar.navigate_to(module)
            self.sidebar.assert_correct_active_state(module)
            self.sidebar.assert_sidebar_collapsed()

    def test_positive_collapsed_settings_navigation(self):
        self.sidebar.collapse_sidebar()
        for module in SETTINGS_MODULES:
            self.sidebar.navigate_to(module)
            self.sidebar.assert_correct_active_state(module)
            self.sidebar.assert_sidebar_collapsed()

    def test_positive_settings_expand(self):
        self.sidebar.collapse_settings()
        original_url = self.page.url
        self.sidebar.expand_settings()
        self.sidebar.assert_settings_menu_order()
        expect(self.sidebar.settings_label).to_have_text("Settings")
        expect(self.sidebar.settings_icon).to_have_class(re.compile(r"\bfa-cog\b"))
        expect(self.page).to_have_url(original_url)
        for module in SETTINGS_MODULES:
            self.sidebar.assert_module_href(module)
            self.sidebar.assert_module_icon(module)

    def test_positive_settings_collapse(self):
        self.sidebar.expand_settings()
        original_url = self.page.url
        self.sidebar.collapse_settings()
        expect(self.page).to_have_url(original_url)
        self.sidebar.assert_correct_active_state("Home")

    def test_positive_settings_expansion_preserved(self):
        self.sidebar.navigate_to("Config")
        self.sidebar.collapse_sidebar()
        self.sidebar.expand_sidebar()
        self.sidebar.assert_correct_active_state("Config")
        self.sidebar.navigate_to("Dashboard")
        expect(self.sidebar.settings_submenu).to_be_visible()
        self.sidebar.assert_correct_active_state("Dashboard")

    @pytest.mark.parametrize("module", ["Dashboard", "Config"])
    def test_positive_active_after_refresh(self, module):
        self.sidebar.navigate_to(module)
        self.sidebar.refresh_page(module)

    def test_positive_browser_back(self):
        self.sidebar.navigate_to("Dashboard")
        self.sidebar.navigate_to("Profiles")
        self.sidebar.go_back("Dashboard")

    def test_positive_browser_forward(self):
        self.sidebar.navigate_to("Dashboard")
        self.sidebar.navigate_to("Config")
        self.sidebar.go_back("Dashboard")
        self.sidebar.go_forward("Config")

    def test_negative_multiple_active_links(self):
        self.sidebar.navigate_to("Activity Logs")
        self.sidebar.navigate_to("Access Control")
        self.sidebar.assert_single_active_link()
        self.sidebar.assert_module_inactive("Activity Logs")

    def test_negative_duplicate_sidebar_items(self):
        self.sidebar.expand_settings()
        hrefs = self.sidebar.all_links.evaluate_all("els => els.map(e => e.getAttribute('href'))")
        names = [n.strip() for n in self.sidebar.all_links.locator("span").all_text_contents()]
        assert len(hrefs) == len(set(hrefs)) == 11
        assert len(names) == len(set(names)) == 11

    def test_negative_settings_active_after_leaving(self):
        self.sidebar.navigate_to("Config")
        self.sidebar.navigate_to("Dashboard")
        self.sidebar.assert_settings_inactive()
        expect(self.sidebar.active_settings_links).to_have_count(0)

    def test_negative_protected_access_after_logout(self):
        from urllib.parse import urljoin
        target = urljoin(self.page.url, self.sidebar.module_path("Dashboard"))
        self.sidebar.logout()
        self.sidebar.assert_login_required()
        self.page.goto(target, wait_until="domcontentloaded", timeout=60000)
        self.sidebar.assert_login_required()


    def test_positive_collapsed_settings_icons_and_labels(self):
        self.sidebar.collapse_settings()
        self.sidebar.collapse_sidebar()
        self.sidebar.expand_settings()
        self.sidebar.assert_sidebar_collapsed()
        self.sidebar.assert_settings_menu_order()
        self.sidebar.assert_collapsed_labels()
        for module in SETTINGS_MODULES:
            self.sidebar.assert_module_icon(module)
        self.sidebar.collapse_settings()
        self.sidebar.assert_sidebar_collapsed()
        self.sidebar.assert_correct_active_state("Home")

    def test_positive_repeated_settings_toggle(self):
        original_url = self.page.url
        for _ in range(3):
            self.sidebar.expand_settings()
            self.sidebar.assert_settings_menu_order()
            self.sidebar.collapse_settings()
        expect(self.page).to_have_url(original_url)
        self.sidebar.assert_correct_active_state("Home")

    @pytest.mark.parametrize("key", ["Enter", "Space"])
    def test_positive_keyboard_sidebar_toggle(self, key):
        self.sidebar.toggle_button.focus()
        expect(self.sidebar.toggle_button).to_be_focused()
        self.sidebar.toggle_button.press(key)
        self.sidebar.assert_sidebar_collapsed()
        self.sidebar.toggle_button.press(key)
        self.sidebar.assert_sidebar_expanded()
        self.sidebar.assert_correct_active_state("Home")

    @pytest.mark.parametrize("key", ["Enter", "Space"])
    def test_positive_keyboard_settings_toggle(self, key):
        self.sidebar.collapse_settings()
        self.sidebar.settings_button.focus()
        expect(self.sidebar.settings_button).to_be_focused()
        self.sidebar.settings_button.press(key)
        expect(self.sidebar.settings_submenu).to_be_visible()
        self.sidebar.settings_button.press(key)
        expect(self.sidebar.settings_submenu).to_be_hidden()

    def test_positive_keyboard_main_navigation(self):
        self.sidebar.module_link("Home").focus()
        self.page.keyboard.press("Tab")
        link = self.sidebar.module_link("Dashboard")
        expect(link).to_be_focused()
        link.press("Enter")
        self.sidebar.assert_correct_url("Dashboard")
        self.sidebar.assert_page_heading("Dashboard")
        self.sidebar.assert_correct_active_state("Dashboard")

    def test_positive_keyboard_settings_navigation(self):
        self.sidebar.expand_settings()
        self.sidebar.settings_button.focus()
        self.page.keyboard.press("Tab")
        link = self.sidebar.module_link("Activity Logs")
        expect(link).to_be_focused()
        link.press("Enter")
        self.sidebar.assert_correct_url("Activity Logs")
        self.sidebar.assert_page_heading("Activity Logs")
        self.sidebar.assert_correct_active_state("Activity Logs")


@pytest.mark.ui
@pytest.mark.parametrize("module", ALL_MODULES)
def test_negative_sidebar_without_authentication(page: Page, base_url: str, module):
    from urllib.parse import urljoin
    sidebar = SidebarPage(page)
    page.goto(urljoin(base_url, sidebar.module_path(module)), wait_until="domcontentloaded", timeout=60000)
    sidebar.assert_login_required()
