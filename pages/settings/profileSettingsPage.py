from playwright.sync_api import Page, expect
from urllib.parse import urlsplit
import re


class ProfileSettingsPage:

    def __init__(self, page: Page):
        self.page = page
        self.main = page.locator("main")

        # Page heading and description
        self.heading = self.main.get_by_role(
            "heading",
            name="Profile Settings",
            exact=True
        )

        self.description = self.main.get_by_text(
            "Manage your profile and the saved signature "
            "used for Risk Assessment approvals.",
            exact=True
        )

        # Profile picture
        self.profile_picture_label = self.main.get_by_text(
            "Profile Picture",
            exact=True
        )

        self.profile_picture = self.main.locator(
            ".profile-upload"
        )

        self.profile_avatar = self.profile_picture.locator(
            ".temp-profile, img"
        )

        # Approval signature
        self.approval_signature_label = self.main.get_by_text(
            "Approval Signature",
            exact=True
        )

        self.signature_container = self.main.locator(
            ".signature-uploader"
        )

        self.signature_image = self.signature_container.locator(
            "img.signature-image"
        )

        self.signature_edit_button = self.signature_container.locator(
            "button.edit-sign"
        )

        # Email
        self.email_label = self.main.locator(
            'label[for="email"]'
        )

        self.email_input = self.main.locator(
            'input[name="email"]'
        )

        # Username
        self.username_label = self.main.locator(
            'label[for="username"]'
        )

        self.username_input = self.main.locator(
            'input[name="username"]'
        )

        # First name
        self.first_name_label = self.main.locator(
            'label[for="firstName"]'
        )

        self.first_name_input = self.main.locator(
            'input[name="firstName"]'
        )

        # Last name
        self.last_name_label = self.main.locator(
            'label[for="lastName"]'
        )

        self.last_name_input = self.main.locator(
            'input[name="lastName"]'
        )

        # Save Changes button
        self.save_changes_button = self.main.get_by_role(
            "button",
            name="Save Changes",
            exact=True
        )

        # Reset Password section
        self.reset_password_heading = self.main.get_by_role(
            "heading",
            name="Reset Password",
            exact=True
        )

        self.reset_password_description = self.main.get_by_text(
            "Change your password.",
            exact=True
        )

        # Old Password
        self.old_password_label = self.main.locator(
            'label[for="oldPassword"]'
        )

        self.old_password_input = self.main.locator(
            'input[name="oldPassword"]'
        )

        self.old_password_eye = self.main.locator(
            '.input-password:has(input[name="oldPassword"]) '
            'button.input-after i.fa-eye'
        )

        # New Password
        self.new_password_label = self.main.locator(
            'label[for="password"]'
        )

        self.new_password_input = self.main.locator(
            'input[name="password"]'
        )

        self.new_password_eye = self.main.locator(
            '.input-password:has(input[name="password"]) '
            'button.input-after i.fa-eye'
        )

        # Password requirements
        self.password_requirements = self.main.locator(
            "ul.pass-validation"
        )

        self.password_length_requirement = (
            self.password_requirements.get_by_text(
                "Password is more than 8 characters",
                exact=True
            )
        )

        self.password_case_requirement = (
            self.password_requirements.get_by_text(
                "Upper and lowercase letters",
                exact=True
            )
        )

        self.password_number_requirement = (
            self.password_requirements.get_by_text(
                "At least one number",
                exact=True
            )
        )

        self.password_special_character_requirement = (
            self.password_requirements.get_by_text(
                "At least one special character",
                exact=True
            )
        )

        # Confirm Password
        self.confirm_password_label = self.main.locator(
            'label[for="confirmPassword"]'
        )

        self.confirm_password_input = self.main.locator(
            'input[name="confirmPassword"]'
        )

        self.confirm_password_eye = self.main.locator(
            '.input-password:has(input[name="confirmPassword"]) '
            'button.input-after i.fa-eye'
        )

        # Change Password button
        self.change_password_button = self.main.get_by_role(
            "button",
            name="Change Password",
            exact=True
        )

    # =========================================================
    # Navigation
    # =========================================================

    def open(self, base_url: str):

        parts = urlsplit(base_url)
        origin = f"{parts.scheme}://{parts.netloc}"

        self.page.goto(
            f"{origin}/nolimit/app/profile-settings",
            wait_until="domcontentloaded",
            timeout=60000
        )

        expect(self.page).to_have_url(
            re.compile(r".*/nolimit/app/profile-settings/?$"),
            timeout=30000
        )

        expect(self.heading).to_be_visible(timeout=30000)

    # =========================================================
    # Visibility verification
    # =========================================================

    def verify_element_visible(self, locator, element_name):

        expect(locator).to_be_visible(timeout=15000)

        print(f"{element_name} is visible.")

    def verify_profile_avatar_visible(self):

        expect(
            self.profile_avatar.filter(visible=True).first
        ).to_be_visible(timeout=15000)

        print("Profile picture or avatar is visible.")