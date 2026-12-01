import os
import re

import pytest
from playwright.sync_api import Page, expect

from pages.loginPage import LoginPage
from pages.settings.profileSettingsPage import ProfileSettingsPage


@pytest.mark.ui
class TestProfileSettings:

    @pytest.fixture(autouse=True)
    def setup_profile_settings(
        self,
        page: Page,
        base_url: str
    ):

        self.page = page

        # Retrieve login credentials
        email = os.getenv("TEST_EMAIL")
        password = os.getenv("TEST_PASSWORD")

        assert email, "TEST_EMAIL is required."
        assert password, "TEST_PASSWORD is required."

        # Login
        login_page = LoginPage(page)

        login_page.open(base_url)
        login_page.enter_email(email)
        login_page.enter_password(password)
        login_page.click_login()

        expect(page).to_have_url(
            re.compile(r".*/nolimit/app/home/?$"),
            timeout=60000
        )

        print("Login successful.")

        # Navigate to Profile Settings
        self.profile = ProfileSettingsPage(page)
        self.profile.open(base_url)

        print("Profile Settings page loaded successfully.")

    # =========================================================
    # PAGE HEADING AND DESCRIPTION
    # =========================================================

    def test_positive_profile_settings_heading_visible(self):

        self.profile.verify_element_visible(
            self.profile.heading,
            "Profile Settings heading"
        )

    def test_positive_profile_settings_description_visible(self):

        self.profile.verify_element_visible(
            self.profile.description,
            "Profile Settings description"
        )

    # =========================================================
    # PROFILE PICTURE
    # =========================================================

    def test_positive_profile_picture_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.profile_picture_label,
            "Profile Picture label"
        )

    def test_positive_profile_picture_or_avatar_visible(self):

        self.profile.verify_profile_avatar_visible()

    # =========================================================
    # APPROVAL SIGNATURE
    # =========================================================

    def test_positive_approval_signature_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.approval_signature_label,
            "Approval Signature label"
        )

    def test_positive_signature_container_visible(self):

        self.profile.verify_element_visible(
            self.profile.signature_container,
            "Approval Signature container"
        )

    def test_positive_saved_signature_image_visible(self):

        self.profile.verify_element_visible(
            self.profile.signature_image,
            "Saved signature image"
        )

    def test_positive_signature_edit_button_visible(self):

        self.profile.verify_element_visible(
            self.profile.signature_edit_button,
            "Signature edit button"
        )

    # =========================================================
    # EMAIL
    # =========================================================

    def test_positive_email_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.email_label,
            "Email label"
        )

    def test_positive_email_input_visible(self):

        self.profile.verify_element_visible(
            self.profile.email_input,
            "Email input field"
        )

    # =========================================================
    # USERNAME
    # =========================================================

    def test_positive_username_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.username_label,
            "Username label"
        )

    def test_positive_username_input_visible(self):

        self.profile.verify_element_visible(
            self.profile.username_input,
            "Username input field"
        )

    # =========================================================
    # FIRST NAME
    # =========================================================

    def test_positive_first_name_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.first_name_label,
            "First Name label"
        )

    def test_positive_first_name_input_visible(self):

        self.profile.verify_element_visible(
            self.profile.first_name_input,
            "First Name input field"
        )

    # =========================================================
    # LAST NAME
    # =========================================================

    def test_positive_last_name_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.last_name_label,
            "Last Name label"
        )

    def test_positive_last_name_input_visible(self):

        self.profile.verify_element_visible(
            self.profile.last_name_input,
            "Last Name input field"
        )

    # =========================================================
    # SAVE CHANGES
    # =========================================================

    def test_positive_save_changes_button_visible(self):

        self.profile.verify_element_visible(
            self.profile.save_changes_button,
            "Save Changes button"
        )

    # =========================================================
    # RESET PASSWORD SECTION
    # =========================================================

    def test_positive_reset_password_heading_visible(self):

        self.profile.verify_element_visible(
            self.profile.reset_password_heading,
            "Reset Password heading"
        )

    def test_positive_reset_password_description_visible(self):

        self.profile.verify_element_visible(
            self.profile.reset_password_description,
            "Reset Password description"
        )

    # =========================================================
    # OLD PASSWORD
    # =========================================================

    def test_positive_old_password_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.old_password_label,
            "Old Password label"
        )

    def test_positive_old_password_input_visible(self):

        self.profile.verify_element_visible(
            self.profile.old_password_input,
            "Old Password input field"
        )

    def test_positive_old_password_eye_icon_visible(self):

        self.profile.verify_element_visible(
            self.profile.old_password_eye,
            "Old Password visibility icon"
        )

    # =========================================================
    # NEW PASSWORD
    # =========================================================

    def test_positive_new_password_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.new_password_label,
            "New Password label"
        )

    def test_positive_new_password_input_visible(self):

        self.profile.verify_element_visible(
            self.profile.new_password_input,
            "New Password input field"
        )

    def test_positive_new_password_eye_icon_visible(self):

        self.profile.verify_element_visible(
            self.profile.new_password_eye,
            "New Password visibility icon"
        )

    # =========================================================
    # PASSWORD REQUIREMENTS
    # =========================================================

    def test_positive_password_length_requirement_visible(self):

        self.profile.verify_element_visible(
            self.profile.password_length_requirement,
            "Password length requirement"
        )

    def test_positive_password_case_requirement_visible(self):

        self.profile.verify_element_visible(
            self.profile.password_case_requirement,
            "Uppercase and lowercase requirement"
        )

    def test_positive_password_number_requirement_visible(self):

        self.profile.verify_element_visible(
            self.profile.password_number_requirement,
            "Password number requirement"
        )

    def test_positive_password_special_character_requirement_visible(
        self
    ):

        self.profile.verify_element_visible(
            self.profile.password_special_character_requirement,
            "Password special character requirement"
        )

    # =========================================================
    # CONFIRM PASSWORD
    # =========================================================

    def test_positive_confirm_password_label_visible(self):

        self.profile.verify_element_visible(
            self.profile.confirm_password_label,
            "Confirm Password label"
        )

    def test_positive_confirm_password_input_visible(self):

        self.profile.verify_element_visible(
            self.profile.confirm_password_input,
            "Confirm Password input field"
        )

    def test_positive_confirm_password_eye_icon_visible(self):

        self.profile.verify_element_visible(
            self.profile.confirm_password_eye,
            "Confirm Password visibility icon"
        )

    # =========================================================
    # CHANGE PASSWORD BUTTON
    # =========================================================

    def test_positive_change_password_button_visible(self):

        self.profile.verify_element_visible(
            self.profile.change_password_button,
            "Change Password button"
        )