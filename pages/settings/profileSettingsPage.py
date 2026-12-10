from config.tenant_loader import tenant_text, tenant_data
import re
from playwright.sync_api import expect
from pages.settings.settingsPage import SettingsPage


class ProfileSettingsPage(SettingsPage):
    PATH = tenant_text('/nolimit/app/profile-settings')
    PROFILE_FIELDS = ('email', 'username', 'firstName', 'lastName')
    PASSWORD_FIELDS = ('oldPassword', 'password', 'confirmPassword')
    HINTS = ('Password is more than 8 characters', 'Upper and lowercase letters',
             'At least one number', 'At least one special character')

    def __init__(self, page, origin):
        super().__init__(page, origin)
        self.heading = self.main.get_by_role('heading', name='Profile Settings', exact=True)
        self.picture = self.main.locator('label.profile-upload')
        self.picture_input = self.main.locator('input#profile')
        self.signature = self.main.locator('.signature-image')
        self.edit_signature = self.main.locator('button.edit-sign')
        self.save_button = self.main.get_by_role('button', name='Save Changes', exact=True)
        self.change_button = self.main.get_by_role('button', name='Change Password', exact=True)
        self.signature_modal = self.main.locator('.modal-z-card').filter(has_text='Draw or upload an image of your signature.').filter(visible=True)

    def open_profile(self):
        self.open('Profile Settings')
        expect(self.field('email')).not_to_have_value('', timeout=self.TIMEOUT)

    def field(self, name):
        return self.main.locator(f'input[name="{name}"]')

    def field_box(self, name):
        return self.main.locator(".input-box").filter(
            has=self.page.locator(f'input[name="{name}"]')
        )

    def toggle(self, name):
        return self.field_box(name).locator('button.input-after')

    def hint(self, index):
        return self.main.locator('.pass-validation li').filter(has_text=self.HINTS[index])

    def open_signature(self):
        self.edit_signature.click()
        expect(self.signature_modal).to_be_visible(timeout=self.TIMEOUT)

    def signature_tab(self, name):
        return self.signature_modal.locator('.tab-z-option').filter(has_text=re.compile(rf'^\s*{name}\s*$'))

    def close_signature(self, method):
        if method == 'cancel':
            self.signature_modal.get_by_role('button', name='Cancel', exact=True).click()
        else:
            self.signature_modal.locator('button.modal-z-close').click()
        expect(self.signature_modal).to_have_count(0)
