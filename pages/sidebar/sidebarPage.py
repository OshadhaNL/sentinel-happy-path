from config.tenant_loader import tenant_text, tenant_data
import re
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import Page, expect


class SidebarPage:

    BASE_PATH = tenant_text("/nolimit/app/")

    MAIN_MODULES = {
        "Home": ("home", "Welcome", "fa-home-alt"),
        "Dashboard": ("dashboard", "Dashboard", "fa-chart-pie"),
        "Onboarding": ("onboarding", "Onboarding", "fa-folder-plus"),
        "Profiles": ("profiles", "Profiles", "fa-users"),
        "Forms": ("property-agent-forms", "Forms", "fa-file-contract"),
        "Transactions": (
            "transaction-activities",
            "Real Estate Transactions",
            "fa-exchange-alt",
        ),
        "Screening": ("screening", "Screening", "fa-globe-americas"),
    }

    SETTINGS_MODULES = {
        "Activity Logs": ("activity-logs", "Activity Logs", "fa-history"),
        "Access Control": ("access-control", "Access Control", "fa-lock-alt"),
        "Profile Settings": (
            "profile-settings",
            "Profile Settings",
            "fa-user-cog",
        ),
        "Config": ("config", "Config", "fa-cogs"),
    }

    ALL_MODULES = {
        **MAIN_MODULES,
        **SETTINGS_MODULES,
    }

    ACTIVE_CLASS = re.compile(r"\bactive\b")
    TOGGLED_CLASS = re.compile(r"\btoggled\b")

    def __init__(self, page: Page):
        self.page = page

    # =====================================================
    # GENERAL LOCATORS
    # =====================================================

    @property
    def sidebar(self):
        return self.page.locator("aside.sidebar")

    @property
    def sidebar_inner(self):
        return self.sidebar.locator(".sidebar-inner")

    @property
    def sidebar_logo(self):
        return self.sidebar.locator(".sidebar-logo img")

    @property
    def sentinel_label(self):
        return self.sidebar.locator(".sidebar-logo-label")

    @property
    def sidebar_footer(self):
        return self.sidebar.locator(".sidebar-footer")

    @property
    def sidebar_menu(self):
        return self.sidebar.locator("ul.sidebar-menu")

    @property
    def toggle_button(self):
        return self.sidebar.locator("button.sidebar-toggle")

    @property
    def toggle_icon(self):
        return self.toggle_button.locator("i")

    @property
    def close_navigation_button(self):
        return self.sidebar.locator("button.sidebar-close-btn")

    @property
    def main_items(self):
        return self.sidebar_menu.locator(":scope > li")

    @property
    def main_links(self):
        return self.sidebar_menu.locator(":scope > li > a")

    @property
    def all_links(self):
        return self.sidebar_menu.locator("a")

    @property
    def active_links(self):
        return self.sidebar_menu.locator("a.active")

    @property
    def current_page_links(self):
        return self.sidebar_menu.locator(
            'a[aria-current="page"]'
        )

    @property
    def active_main_links(self):
        return self.sidebar_menu.locator(":scope > li > a.active")

    # =====================================================
    # SETTINGS LOCATORS
    # =====================================================

    @property
    def settings_button(self):
        return self.sidebar.locator("button.sidebar-group-btn")

    @property
    def settings_icon(self):
        return self.settings_button.locator("i").first

    @property
    def settings_label(self):
        return self.settings_button.locator("span")

    @property
    def settings_chevron(self):
        return self.settings_button.locator(
            ".sidebar-group-chevron"
        )

    @property
    def settings_submenu(self):
        return self.sidebar.locator("ul.sidebar-submenu")

    @property
    def settings_links(self):
        return self.settings_submenu.locator("a")

    @property
    def active_settings_links(self):
        return self.settings_submenu.locator("a.active")

    # =====================================================
    # MODULE LOCATORS
    # =====================================================

    def module_path(self, module):
        if module not in self.ALL_MODULES:
            raise ValueError(f"Unknown sidebar module: {module}")

        return self.BASE_PATH + self.ALL_MODULES[module][0]

    def module_link(self, module):
        path = self.module_path(module)

        return self.sidebar.locator(
            f'a[href="{path}"]'
        )

    def module_label(self, module):
        return self.module_link(module).locator("span")

    def module_icon(self, module):
        return self.module_link(module).locator("i").first

    def module_heading(self, module):
        heading = self.ALL_MODULES[module][1]

        return self.page.get_by_role(
            "heading",
            name=heading,
            exact=True,
        )

    # =====================================================
    # SIDEBAR GENERAL ASSERTIONS
    # =====================================================

    def assert_sidebar_visible(self):
        expect(self.sidebar).to_be_visible(timeout=15000)

    def assert_logo_visible(self):
        expect(self.sidebar_logo).to_be_visible()

        expect(self.sidebar_logo).to_have_attribute(
            "alt",
            "SENTINEL",
        )

        expect(self.sidebar_logo).to_have_js_property(
            "complete",
            True,
        )

        self.page.wait_for_function("""() => { const img = document.querySelector('aside.sidebar .sidebar-logo img'); return img && img.complete && img.naturalWidth > 0; }""", timeout=30000)

    def assert_main_menu_order(self):
        expected = list(self.MAIN_MODULES.keys()) + ["Settings"]

        labels = self.main_items.locator(
            ":scope > a > span, :scope > button > span"
        )

        expect(labels).to_have_text(expected)

    def assert_settings_menu_order(self):
        self.expand_settings()

        expect(
            self.settings_links.locator("span")
        ).to_have_text(list(self.SETTINGS_MODULES.keys()))

    def assert_module_href(self, module):
        expect(self.module_link(module)).to_have_attribute(
            "href",
            self.module_path(module),
        )

    def assert_module_icon(self, module):
        expected_icon = self.ALL_MODULES[module][2]

        icon = self.module_icon(module)

        expect(icon).to_be_visible()

        expect(icon).to_have_class(
            re.compile(rf"\b{re.escape(expected_icon)}\b")
        )

    # =====================================================
    # SETTINGS EXPAND / COLLAPSE
    # =====================================================

    def is_settings_expanded(self):
        return self.settings_submenu.is_visible()

    def expand_settings(self):
        expect(self.settings_button).to_be_visible()

        if not self.is_settings_expanded():
            self.settings_button.click()

        expect(self.settings_submenu).to_be_visible()

        expect(self.settings_links).to_have_count(4)

        expect(self.settings_chevron).to_have_class(
            re.compile(r"\bfa-chevron-up\b")
        )

    def collapse_settings(self):
        if self.is_settings_expanded():
            self.settings_button.click()

        expect(self.settings_submenu).to_be_hidden()

        expect(self.settings_chevron).to_have_class(
            re.compile(r"\bfa-chevron-down\b")
        )

    # =====================================================
    # SIDEBAR EXPAND / COLLAPSE
    # =====================================================

    def is_sidebar_collapsed(self):
        classes = self.sidebar.get_attribute("class") or ""

        return "toggled" in classes.split()

    def collapse_sidebar(self):
        self.assert_sidebar_visible()

        if not self.is_sidebar_collapsed():
            self.toggle_button.click()

        expect(self.sidebar).to_have_class(
            self.TOGGLED_CLASS
        )

        expect(self.toggle_icon).to_have_class(
            re.compile(r"\bfa-chevron-double-right\b")
        )

    def expand_sidebar(self):
        self.assert_sidebar_visible()

        if self.is_sidebar_collapsed():
            self.toggle_button.click()

        expect(self.sidebar).not_to_have_class(
            self.TOGGLED_CLASS
        )

        expect(self.toggle_icon).to_have_class(
            re.compile(r"\bfa-chevron-double-left\b")
        )

    def sidebar_width(self):
        self.page.wait_for_function("""async () => {
            const el = document.querySelector('aside.sidebar');
            if (!el) return false;
            const w = el.getBoundingClientRect().width;
            await new Promise(r => setTimeout(r, 120));
            return Math.abs(el.getBoundingClientRect().width - w) < 0.1;
        }""", timeout=10000)
        return self.sidebar.evaluate(
            "element => element.getBoundingClientRect().width"
        )

    def assert_collapsed_labels(self):
        for label in [self.sentinel_label, self.sidebar_footer,
                      self.settings_label, *[self.module_label(m) for m in self.MAIN_MODULES]]:
            expect(label).to_be_hidden()
        if self.is_settings_expanded():
            for module in self.SETTINGS_MODULES:
                expect(self.module_label(module)).to_be_hidden()

    def assert_sidebar_collapsed(self):
        expect(self.sidebar).to_have_class(
            self.TOGGLED_CLASS
        )

        expect(self.toggle_icon).to_have_class(
            re.compile(r"\bfa-chevron-double-right\b")
        )

    def assert_sidebar_expanded(self):
        expect(self.sidebar).not_to_have_class(
            self.TOGGLED_CLASS
        )

        expect(self.toggle_icon).to_have_class(
            re.compile(r"\bfa-chevron-double-left\b")
        )

    # =====================================================
    # NAVIGATION
    # =====================================================

    def navigate_to(self, module):
        if module in self.SETTINGS_MODULES:
            self.expand_settings()

        link = self.module_link(module)

        expect(link).to_be_visible()
        expect(link).to_be_enabled()

        link.click()

        self.assert_correct_url(module)
        self.assert_page_heading(module)

    def assert_correct_url(self, module):
        path = self.module_path(module)

        expect(self.page).to_have_url(
            re.compile(
                rf"{re.escape(path)}/?(?:[?#].*)?$"
            ),
            timeout=20000,
        )

    def assert_page_heading(self, module):
        expect(
            self.module_heading(module)
        ).to_be_visible(timeout=30000)

    def direct_navigation(self, module):
        self.page.goto(urljoin(self.page.url, self.module_path(module)), wait_until="domcontentloaded", timeout=60000)

        self.assert_correct_url(module)
        self.assert_page_heading(module)

    # =====================================================
    # ACTIVE STATE
    # =====================================================

    def assert_module_active(self, module):
        link = self.module_link(module)

        expect(link).to_have_class(self.ACTIVE_CLASS)

        expect(link).to_have_attribute(
            "aria-current",
            "page",
        )

    def assert_module_inactive(self, module):
        link = self.module_link(module)

        expect(link).not_to_have_class(
            self.ACTIVE_CLASS
        )

        expect(link).not_to_have_attribute(
            "aria-current",
            "page",
        )

    def assert_single_active_link(self):
        expect(self.active_links).to_have_count(1)

        expect(self.current_page_links).to_have_count(1)

    def assert_settings_active(self):
        expect(self.settings_button).to_have_class(
            self.ACTIVE_CLASS
        )

        expect(self.settings_icon).to_have_class(
            re.compile(r"\bfas\b")
        )

    def assert_settings_inactive(self):
        expect(self.settings_button).not_to_have_class(
            self.ACTIVE_CLASS
        )

        expect(self.settings_icon).to_have_class(
            re.compile(r"\bfal\b")
        )

    def assert_correct_active_state(self, module):
        self.assert_sidebar_visible()
        self.assert_module_active(module)
        self.assert_single_active_link()

        for other_module in self.MAIN_MODULES:
            if other_module != module:
                self.assert_module_inactive(other_module)

        if module in self.SETTINGS_MODULES:
            self.assert_settings_active()

            expect(self.active_main_links).to_have_count(0)

            expect(self.active_settings_links).to_have_count(1)

            expect(self.settings_submenu).to_be_visible()

        else:
            self.assert_settings_inactive()

            expect(self.active_main_links).to_have_count(1)

            expect(self.active_settings_links).to_have_count(0)

        # Check inactive submenu links when rendered.
        if self.is_settings_expanded():
            for other_module in self.SETTINGS_MODULES:
                if other_module != module:
                    self.assert_module_inactive(other_module)

    # =====================================================
    # ACTIVE / INACTIVE APPEARANCE
    # =====================================================

    def assert_active_icon_style(self, module):
        expect(
            self.module_icon(module)
        ).to_have_class(
            re.compile(r"\bfas\b")
        )

    def assert_inactive_icon_style(self, module):
        expect(
            self.module_icon(module)
        ).to_have_class(
            re.compile(r"\bfal\b")
        )

    def assert_active_text_style(self, module):
        expect(
            self.module_link(module)
        ).to_have_class(
            re.compile(r"\btext-gray-950\b")
        )

    def assert_inactive_text_style(self, module):
        link = self.module_link(module)

        expect(link).to_have_class(
            re.compile(r"\btext-gray-500\b")
        )

        expect(link).not_to_have_class(
            re.compile(r"\btext-gray-950\b")
        )

    def icon_colour(self, module):
        return self.module_icon(module).evaluate(
            "element => getComputedStyle(element).color"
        )

    def text_colour(self, module):
        return self.module_label(module).evaluate(
            "element => getComputedStyle(element).color"
        )

    def assert_active_inactive_colours(self, module):
        inactive_module = (
            "Dashboard" if module == "Home" else "Home"
        )

        assert self.icon_colour(module) != self.icon_colour(
            inactive_module
        ), f"Active icon colour is incorrect for {module}."

        assert self.text_colour(module) != self.text_colour(
            inactive_module
        ), f"Active text colour is incorrect for {module}."

    # =====================================================
    # BROWSER NAVIGATION
    # =====================================================

    def refresh_page(self, module):
        self.page.reload(wait_until="domcontentloaded", timeout=60000)

        self.assert_correct_url(module)
        self.assert_page_heading(module)
        self.assert_correct_active_state(module)

    def go_back(self, module):
        self.page.go_back(wait_until="domcontentloaded")

        self.assert_correct_url(module)
        self.assert_page_heading(module)
        self.assert_correct_active_state(module)

    def go_forward(self, module):
        self.page.go_forward(wait_until="domcontentloaded")

        self.assert_correct_url(module)
        self.assert_page_heading(module)
        self.assert_correct_active_state(module)

    # =====================================================
    # LOGOUT
    # =====================================================

    def logout(self):
        self.page.get_by_title(
            "Logout",
            exact=True,
        ).click()

        dialog = self.page.get_by_role(
            "dialog",
            name="Confirm Logout",
        )

        expect(dialog).to_be_visible()

        with self.page.expect_response(
            lambda r: urlsplit(r.url).path.rstrip("/") == "/api/v1/auth/logout"
            and r.request.method == "POST", timeout=30000
        ) as pending:
            dialog.get_by_role("button", name="Yes, Logout", exact=True).click()
        response = pending.value
        assert response.ok, f"Logout failed: HTTP {response.status}"
        response.finished()

        expect(self.page).to_have_url(
            re.compile(tenant_text(r"/nolimit/login/?(?:[?#].*)?$")),
            timeout=20000,
        )

        expect(self.sidebar).to_be_hidden()
    def assert_login_required(self):
        expect(self.page).to_have_url(re.compile(tenant_text(r"/nolimit/login/?(?:[?#].*)?$")), timeout=30000)
        expect(self.page.get_by_role("heading", name="Log in", exact=True)).to_be_visible()
        expect(self.sidebar).to_be_hidden()
