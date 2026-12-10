from config.tenant_loader import tenant_text, tenant_data
import re

from playwright.sync_api import expect


SETTINGS_ROUTES = {
    "Activity Logs": tenant_text("/nolimit/app/activity-logs"),
    "Access Control": tenant_text("/nolimit/app/access-control"),
    "Profile Settings": tenant_text("/nolimit/app/profile-settings"),
    "Config": tenant_text("/nolimit/app/config"),
}


class SettingsPage:

    TIMEOUT = 30000

    def __init__(self, page, origin):

        self.page = page
        self.origin = origin

        self.main = page.locator("main")

        self.sidebar = page.get_by_role("complementary")

        self.modal = page.locator(
            ".modal-z-open .modal-z-card"
        ).filter(visible=True)

        self.rows = self.main.locator(
            "tbody tr.ant-table-row[data-row-key]"
        )

        self.empty_state = self.main.locator(
            ".empty-table"
        )

        # Settings button contains additional icon
        # characters in its accessible name.

        self.settings_menu = self.sidebar.get_by_role(
            "button",
            name=re.compile(r"\bSettings\b"),
        )

        # Use confirmed href attributes instead of
        # exact accessible names.

        self.activity_logs_link = self.sidebar.locator(
            tenant_text('a[href="/nolimit/app/activity-logs"]')
        )

        self.access_control_link = self.sidebar.locator(
            tenant_text('a[href="/nolimit/app/access-control"]')
        )

        self.profile_settings_link = self.sidebar.locator(
            tenant_text('a[href="/nolimit/app/profile-settings"]')
        )

        self.config_link = self.sidebar.locator(
            tenant_text('a[href="/nolimit/app/config"]')
        )

        self.settings_links = {
            "Activity Logs": self.activity_logs_link,
            "Access Control": self.access_control_link,
            "Profile Settings": self.profile_settings_link,
            "Config": self.config_link,
        }

    # ==================================================
    # Direct navigation
    # ==================================================

    def open(self, name):

        assert name in SETTINGS_ROUTES, (
            f"Unknown Settings module: {name}"
        )

        self.page.goto(
            self.origin + SETTINGS_ROUTES[name],
            wait_until="domcontentloaded",
        )

        expect(
            self.main.get_by_role(
                "heading",
                name=name,
                exact=True,
            )
        ).to_be_visible(timeout=self.TIMEOUT)

        print(f"{name} page loaded successfully.")

    # ==================================================
    # Settings menu
    # ==================================================

    def expand_settings(self):

        expect(self.settings_menu).to_be_visible(
            timeout=self.TIMEOUT
        )

        print("Settings menu located.")

        if not self.activity_logs_link.is_visible():

            self.settings_menu.scroll_into_view_if_needed()

            self.settings_menu.click()

            print("Settings menu clicked.")

        expect(
            self.activity_logs_link
        ).to_be_visible(timeout=self.TIMEOUT)

        print("Settings submenu expanded successfully.")

    def collapse_settings(self):

        expect(self.settings_menu).to_be_visible(
            timeout=self.TIMEOUT
        )

        if self.activity_logs_link.is_visible():

            self.settings_menu.click()

        expect(
            self.activity_logs_link
        ).to_be_hidden(timeout=self.TIMEOUT)

        print("Settings submenu collapsed successfully.")

    def get_settings_link(self, name):

        assert name in self.settings_links, (
            f"Unknown Settings module: {name}"
        )

        return self.settings_links[name]

    def open_from_sidebar(self, name):

        self.expand_settings()

        link = self.get_settings_link(name)

        expect(link).to_be_visible(
            timeout=self.TIMEOUT
        )

        link.scroll_into_view_if_needed()

        print(f"{name} sidebar link located.")

        link.click()

        print(f"{name} sidebar link clicked.")

        expect(self.page).to_have_url(
            re.compile(
                rf".*{re.escape(SETTINGS_ROUTES[name])}"
                r"/?(?:[?#].*)?$"
            ),
            timeout=self.TIMEOUT,
        )

        expect(
            self.main.get_by_role(
                "heading",
                name=name,
                exact=True,
            )
        ).to_be_visible(timeout=self.TIMEOUT)

        print(f"{name} page loaded successfully.")

    # ==================================================
    # Access Control
    # ==================================================

    def open_add_user(self):

        self.open("Access Control")

        self.main.get_by_role(
            "button",
            name="Add User",
            exact=True,
        ).first.click()

        expect(
            self.modal.get_by_role(
                "heading",
                name="Add User",
                exact=True,
            )
        ).to_be_visible()

    def open_invites(self):

        self.open("Access Control")

        self.main.locator(
            ".tab-z-option"
        ).filter(
            has_text="Invite Client"
        ).click()

        expect(
            self.main.get_by_role(
                "heading",
                name="Invite Client",
                exact=True,
            )
        ).to_be_visible()

    def open_invite_form(self):

        self.open_invites()

        self.main.get_by_role(
            "button",
            name="Invite New Client",
            exact=True,
        ).click()

        expect(
            self.modal.get_by_role(
                "heading",
                name="Invite New Client",
                exact=True,
            )
        ).to_be_visible()

    # ==================================================
    # Shared modal methods
    # ==================================================

    def cancel_modal(self):

        self.modal.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(self.modal).to_have_count(0)

    # ==================================================
    # Shared table methods
    # ==================================================

    def wait_for_table(self):

        expect(
            self.main.locator(
                "tbody tr.ant-table-row[data-row-key], "
                ".empty-table, tbody .ant-empty"
            ).filter(visible=True).first
        ).to_be_visible(timeout=self.TIMEOUT)

    def headers(self):

        expect(
            self.main.locator("thead th").first
        ).to_be_visible()

        return [
            text.strip()
            for text in self.main.locator(
                "thead th"
            ).all_text_contents()
            if text.strip()
        ]

    # ==================================================
    # Profile Settings
    # ==================================================

    def password_hint(self, text):

        return self.main.locator(
            "li"
        ).filter(has_text=text)