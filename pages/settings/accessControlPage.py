from config.tenant_loader import tenant_text, tenant_data
import re

from playwright.sync_api import Page, expect

from pages.settings.settingsPage import SettingsPage


class AccessControlPage(SettingsPage):

    PAGE_NAME = "Access Control"
    PAGE_ROUTE = tenant_text("/nolimit/app/access-control")

    DESCRIPTION = (
        "Manages user permissions and system access levels."
    )

    def __init__(self, page: Page, origin: str):

        super().__init__(page, origin)

        self.page = page
        self.origin = origin

        self.main = page.locator("main")

        # ==========================================
        # PAGE HEADER
        # ==========================================

        self.heading = self.main.get_by_role(
            "heading",
            name="Access Control",
            exact=True,
        )

        self.description = self.main.get_by_text(
            self.DESCRIPTION,
            exact=True,
        )

        # ==========================================
        # TABS
        # ==========================================

        self.user_management_tab = self.main.locator(
            ".tab-z-option"
        ).filter(has_text="User Management")

        self.invite_client_tab = self.main.locator(
            ".tab-z-option"
        ).filter(has_text="Invite Client")

        self.user_management_heading = self.main.get_by_role(
            "heading",
            name="User Management",
            exact=True,
        )

        self.invite_client_heading = self.main.get_by_role(
            "heading",
            name="Invite Client",
            exact=True,
        )

        self.user_management_icon = (
            self.user_management_tab.locator(
                "i.fa-users-cog"
            )
        )

        self.invite_client_icon = (
            self.invite_client_tab.locator(
                "i.fa-user-plus"
            )
        )

        # ==========================================
        # USER MANAGEMENT
        # ==========================================

        self.add_user_button = self.main.get_by_role(
            "button",
            name="Add User",
            exact=True,
        ).filter(visible=True)

        self.user_name_links = self.main.locator(
            "tbody tr.ant-table-row span.table-link"
        )

        self.access_type_header = self.main.locator(
            'th[aria-label="Access Type"]'
        )

        self.sort_up_icon = self.access_type_header.locator(
            "i.ri-arrow-up-s-line"
        )

        self.sort_down_icon = self.access_type_header.locator(
            "i.ri-arrow-down-s-line"
        )

        # ==========================================
        # TABLE
        # ==========================================

        self.table = self.main.locator(
            ".ant-table-wrapper table"
        )

        self.table_headers = self.table.locator(
            "thead th"
        )

        self.rows = self.table.locator(
            "tbody tr.ant-table-row"
        )

        self.loading_spinner = self.main.locator(
            ".ant-spin-spinning"
        )

        self.empty_state = self.main.locator(
            ".empty-table, .ant-empty"
        ).filter(visible=True)

        # ==========================================
        # PAGINATION
        # ==========================================

        self.pagination = self.main.locator(
            ".ant-pagination"
        )

        self.previous_page = self.pagination.locator(
            'li[title="Previous Page"] button'
        )

        self.next_page = self.pagination.locator(
            'li[title="Next Page"] button'
        )

        self.active_page = self.pagination.locator(
            ".ant-pagination-item-active"
        )

        self.page_size_selector = self.pagination.locator(
            ".ant-pagination-options-size-changer"
        )

        # ==========================================
        # ADD USER MODAL
        # ==========================================

        self.add_user_modal = self.get_modal("Add User")

        self.add_user_title = self.add_user_modal.locator(
            ":scope > .modal-z-title > h6"
        )

        self.add_first_name = self.add_user_modal.locator(
            'input[name="firstName"]'
        )

        self.add_last_name = self.add_user_modal.locator(
            'input[name="lastName"]'
        )

        self.add_email = self.add_user_modal.locator(
            'input[name="email"]'
        )

        self.add_role_dropdown = self.add_user_modal.locator(
            ".ant-select-selector"
        )

        self.add_role_placeholder = self.add_user_modal.locator(
            ".ant-select-selection-placeholder"
        )

        self.add_selected_role = self.add_user_modal.locator(
            ".ant-select-selection-item"
        )

        self.add_user_submit = self.add_user_modal.get_by_role(
            "button",
            name="Add User",
            exact=True,
        )

        self.add_user_cancel = self.add_user_modal.locator(
            ":scope > .modal-z-body > div > .custom-form"
        ).get_by_role(
            "button",
            name="Cancel",
            exact=True,
        )

        self.add_user_close = self.add_user_modal.locator(
            ":scope > button.modal-z-close"
        )

        # ==========================================
        # EDIT USER MODAL
        # ==========================================

        self.edit_user_modal = self.get_modal("Edit User")

        self.edit_user_title = self.edit_user_modal.locator(
            ":scope > .modal-z-title > h6"
        )

        self.edit_first_name = self.edit_user_modal.locator(
            'input[name="firstName"]'
        )

        self.edit_last_name = self.edit_user_modal.locator(
            'input[name="lastName"]'
        )

        self.edit_email = self.edit_user_modal.locator(
            'input[name="email"]'
        )

        self.edit_role_dropdown = self.edit_user_modal.locator(
            ".ant-select-selector"
        )

        self.edit_selected_role = self.edit_user_modal.locator(
            ".ant-select-selection-item"
        )

        self.revoke_access_button = (
            self.edit_user_modal.get_by_role(
                "button",
                name="Revoke Access",
                exact=True,
            )
        )

        self.change_access_button = (
            self.edit_user_modal.get_by_role(
                "button",
                name="Change Access",
                exact=True,
            )
        )

        self.reset_password_button = (
            self.edit_user_modal.get_by_role(
                "button",
                name="Reset password",
                exact=True,
            )
        )

        self.save_changes_button = (
            self.edit_user_modal.get_by_role(
                "button",
                name="Save changes",
                exact=True,
            )
        )

        self.edit_user_cancel = self.edit_user_modal.locator(
            ":scope > .modal-z-body > div > .custom-form"
        ).get_by_role(
            "button",
            name="Cancel",
            exact=True,
        )

        self.edit_user_close = self.edit_user_modal.locator(
            ":scope > button.modal-z-close"
        )

        # ==========================================
        # ROLE DROPDOWN OPTIONS
        # ==========================================

        self.visible_dropdown = page.locator(
            ".ant-select-dropdown:visible"
        )

        self.role_options = self.visible_dropdown.locator(
            ".ant-select-item-option-content"
        )

        # ==========================================
        # CONFIRMATION MODALS
        # ==========================================

        self.role_change_modal = self.get_modal(
            "Confirm role change"
        )

        self.delete_user_modal = self.get_modal(
            "Delete User"
        )

        self.password_reset_modal = self.get_modal(
            "Password Reset Successful"
        )

        # ==========================================
        # INVITE CLIENT
        # ==========================================

        self.invite_new_client_button = (
            self.main.get_by_role(
                "button",
                name="Invite New Client",
                exact=True,
            ).filter(visible=True)
        )

        self.invite_new_client_modal = self.get_modal(
            "Invite New Client"
        )

        self.invite_modal_close = (
            self.invite_new_client_modal.locator(
                ":scope > button.modal-z-close"
            )
        )

        self.reset_login_buttons = self.rows.get_by_role(
            "button",
            name="Reset Login",
            exact=True,
        )

        self.copy_invitation_buttons = self.rows.locator(
            "button:has(i.fa-copy)"
        )

        self.delete_invitation_buttons = self.rows.locator(
            "button:has(i.fa-trash-alt)"
        )

        self.delete_invite_modal = self.get_modal(
            "Delete Invite"
        )

        self.share_invitation_modal = self.get_modal(
            "Share Invitation"
        )

        # ==========================================
        # LOGIN / SECURITY
        # ==========================================

        self.login_heading = page.get_by_role(
            "heading",
            name="Log in",
            exact=True,
        )

        self.logout_button = page.locator(
            'button[title="Logout"]'
        )

    # ==============================================
    # COMMON METHODS
    # ==============================================

    def get_modal(self, title):

        return self.page.locator(
            ".modal-z-card:visible"
        ).filter(
            has=self.page.locator(
                ":scope > .modal-z-title"
            ).get_by_text(
                title,
                exact=True,
            )
        )

    def open(self, name="Access Control"):

        self.page.goto(
            self.origin + self.PAGE_ROUTE,
            wait_until="domcontentloaded",
        )

        self.verify_page_loaded()

    def open_from_sidebar(self, name="Access Control"):

        sidebar = self.page.get_by_role(
            "complementary"
        )

        settings_menu = sidebar.get_by_role(
            "button",
            name=re.compile(r"Settings"),
        )

        access_link = sidebar.locator(
            f'a[href="{self.PAGE_ROUTE}"]'
        )

        expect(settings_menu).to_be_visible(
            timeout=30000
        )

        if not access_link.is_visible():

            settings_menu.click()

        expect(access_link).to_be_visible(
            timeout=15000
        )

        access_link.scroll_into_view_if_needed()
        access_link.click()

        self.verify_page_loaded()

    def verify_page_loaded(self):

        expect(self.page).to_have_url(
            re.compile(
                rf".*{re.escape(self.PAGE_ROUTE)}"
                r"/?(?:[?#].*)?$"
            ),
            timeout=30000,
        )

        expect(self.heading).to_be_visible(
            timeout=30000
        )

        expect(self.description).to_be_visible()

    def wait_for_table(self):

        expect(self.loading_spinner).to_have_count(
            0,
            timeout=30000,
        )

        expect(
            self.rows.first.or_(self.empty_state.first)
        ).to_be_visible(
            timeout=30000
        )

    def require_rows(self):

        self.wait_for_table()

        expect(self.rows.first).to_be_visible(
            timeout=15000
        )

    def headers(self):

        expect(
            self.table_headers.first
        ).to_be_visible()

        return [
            text.strip()
            for text in self.table_headers.all_text_contents()
            if text.strip()
        ]

    def get_row_values(self, row):

        return [
            " ".join(value.split())
            for value in row.locator(
                "td"
            ).all_inner_texts()
        ]

    def get_column_values(self, column_index):

        self.require_rows()

        return [
            row.locator("td").nth(
                column_index
            ).inner_text().strip()

            for row in self.rows.all()
        ]

    # ==============================================
    # TAB METHODS
    # ==============================================

    def open_user_management(self):

        self.user_management_tab.click()

        expect(
            self.user_management_heading
        ).to_be_visible()

        expect(
            self.user_management_tab
        ).to_have_class(
            re.compile(r"\bactive\b")
        )

        self.wait_for_table()

    def open_invite_client(self):

        self.invite_client_tab.click()

        expect(
            self.invite_client_heading
        ).to_be_visible()

        expect(
            self.invite_client_tab
        ).to_have_class(
            re.compile(r"\bactive\b")
        )

        self.wait_for_table()

    # ==============================================
    # ADD USER METHODS
    # ==============================================

    def open_add_user(self):

        self.open_user_management()

        self.add_user_button.click()

        expect(
            self.add_user_modal
        ).to_be_visible()

    def fill_add_user_form(
        self,
        first_name,
        last_name,
        email,
        role=None,
    ):

        self.add_first_name.fill(first_name)
        self.add_last_name.fill(last_name)
        self.add_email.fill(email)

        if role is not None:

            self.select_add_role(role)

    def cancel_add_user(self):

        self.add_user_cancel.click()

        expect(
            self.add_user_modal
        ).to_be_hidden()

    def close_add_user(self):

        self.add_user_close.click()

        expect(
            self.add_user_modal
        ).to_be_hidden()

    # ==============================================
    # ROLE METHODS
    # ==============================================

    def open_role_dropdown(self, mode="add"):

        if mode == "add":

            self.add_role_dropdown.click()

        elif mode == "edit":

            self.edit_role_dropdown.click()

        else:

            raise ValueError(
                f"Unsupported role mode: {mode}"
            )

        expect(
            self.role_options.first
        ).to_be_visible()

    def get_available_roles(self, mode="add"):

        self.open_role_dropdown(mode)

        roles = [
            text.strip()
            for text in self.role_options.all_inner_texts()
        ]

        self.page.keyboard.press("Escape")

        return roles

    def select_role(self, role, mode="add"):

        self.open_role_dropdown(mode)

        option = self.role_options.filter(
            has_text=re.compile(
                rf"^{re.escape(role)}$"
            )
        )

        expect(option).to_have_count(1)

        option.click()

        selected = (
            self.add_selected_role
            if mode == "add"
            else self.edit_selected_role
        )

        expect(selected).to_have_text(role)

    def select_add_role(self, role):

        self.select_role(role, mode="add")

    def select_edit_role(self, role):

        self.select_role(role, mode="edit")

    # ==============================================
    # EDIT USER METHODS
    # ==============================================

    def open_edit_user(self, row_index=0):

        self.require_rows()

        row = self.rows.nth(row_index)

        expect(row).to_be_visible()

        values = self.get_row_values(row)

        row.locator("span.table-link").click()

        expect(self.edit_user_modal).to_be_visible(
            timeout=15000
        )

        expect(self.edit_first_name).not_to_have_value(
            "",
            timeout=15000,
        )

        expect(self.edit_email).to_have_value(
            values[3],
            timeout=15000,
        )

        return {
            "name": values[1],
            "username": values[2],
            "email": values[3],
            "status": values[4],
            "role": values[5],
        }

    def cancel_edit_user(self):

        self.edit_user_cancel.click()

        expect(
            self.edit_user_modal
        ).to_be_hidden()

    def close_edit_user(self):

        self.edit_user_close.click()

        expect(
            self.edit_user_modal
        ).to_be_hidden()

    def open_role_change_confirmation(self):

        self.change_access_button.click()

        expect(
            self.role_change_modal
        ).to_be_visible()

    def cancel_role_change(self):

        self.role_change_modal.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(
            self.role_change_modal
        ).to_be_hidden()

    def open_revoke_confirmation(self):

        self.revoke_access_button.click()

        expect(
            self.delete_user_modal
        ).to_be_visible()

    def cancel_revoke_confirmation(self):

        self.delete_user_modal.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(
            self.delete_user_modal
        ).to_be_hidden()

    # ==============================================
    # SORTING
    # ==============================================

    def sort_access_type(self):

        self.access_type_header.scroll_into_view_if_needed()

        self.access_type_header.hover()

        self.access_type_header.click()

        self.wait_for_table()

    # ==============================================
    # PAGINATION
    # ==============================================

    def current_page_number(self):

        expect(
            self.active_page
        ).to_be_visible()

        return int(
            self.active_page.get_attribute("title")
        )

    def go_to_next_page(self):

        old_page = self.current_page_number()

        expect(self.next_page).to_be_enabled()

        self.next_page.click()

        expect(
            self.active_page
        ).to_have_attribute(
            "title",
            str(old_page + 1),
        )

        self.wait_for_table()

    def go_to_previous_page(self):

        old_page = self.current_page_number()

        expect(self.previous_page).to_be_enabled()

        self.previous_page.click()

        expect(
            self.active_page
        ).to_have_attribute(
            "title",
            str(old_page - 1),
        )

        self.wait_for_table()

    # ==============================================
    # INVITATION METHODS
    # ==============================================

    def open_invite_form(self):

        self.open_invite_client()

        self.invite_new_client_button.click()

        expect(
            self.invite_new_client_modal
        ).to_be_visible()

    def close_invite_form(self):

        self.invite_modal_close.click()

        expect(
            self.invite_new_client_modal
        ).to_be_hidden()

    def get_active_invitation_rows(self):

        return self.rows.filter(
            has=self.page.locator(
                "td:nth-child(6)"
            ).get_by_text(
                "Active",
                exact=True,
            )
        )

    def get_expired_invitation_rows(self):

        return self.rows.filter(
            has=self.page.locator(
                "td:nth-child(6)"
            ).get_by_text(
                "Expired",
                exact=True,
            )
        )

    def open_delete_invitation(self, row_index=0, target_row=None):

        self.require_rows()

        row = (
            target_row
            if target_row is not None
            else self.rows.nth(row_index)
        )

        expect(row).to_have_count(1)
        expect(row).to_be_visible()

        delete_button = row.locator(
            "button:has(i.fa-trash-alt)"
        )

        expect(delete_button).to_have_count(1)
        expect(delete_button).to_be_enabled()

        # Wait for the exact row to settle after asynchronous table hydration.
        # Never force a click or fall back to another row.
        self.wait_for_table()
        expect(row).to_have_count(1, timeout=30000)
        expect(delete_button).to_be_visible(timeout=30000)
        delete_button.scroll_into_view_if_needed(timeout=30000)
        delete_button.click(timeout=60000)

        expect(self.delete_invite_modal).to_be_visible(
            timeout=15000
        )

    def close_delete_invitation(self):

        expect(self.delete_invite_modal).to_be_visible()

        close_button = self.delete_invite_modal.locator(
            ":scope > button.modal-z-close"
        )

        expect(close_button).to_have_count(1)
        expect(close_button).to_be_visible()
        expect(close_button).to_be_enabled()

        close_button.click()

        expect(self.delete_invite_modal).to_be_hidden(
            timeout=15000
        )

        self.wait_for_table()
    def cancel_delete_invitation(self):

        self.delete_invite_modal.get_by_role(
            "button",
            name="Cancel",
            exact=True,
        ).click()

        expect(
            self.delete_invite_modal
        ).to_be_hidden()

    def close_delete_invitation(self):

        self.delete_invite_modal.locator(
            ":scope > button.modal-z-close"
        ).click()

        expect(
            self.delete_invite_modal
        ).to_be_hidden()

    def open_share_invitation(self):

        active_rows = self.get_active_invitation_rows()

        expect(active_rows.first).to_be_visible()

        active_rows.first.locator(
            "button:has(i.fa-copy)"
        ).click()

        expect(
            self.share_invitation_modal
        ).to_be_visible()

    def close_share_invitation(self):

        self.share_invitation_modal.get_by_role(
            "button",
            name="Close",
            exact=True,
        ).click()

        expect(
            self.share_invitation_modal
        ).to_be_hidden()

    # ==============================================
    # VALIDATION
    # ==============================================

    def get_field_error(self, modal, field_name):

        field = modal.locator(
            ".input-box"
        ).filter(
            has=self.page.locator(
                f'input[name="{field_name}"]'
            )
        )

        return field.locator(
            ".err-meg"
        ).filter(visible=True)
