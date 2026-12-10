from config.tenant_loader import tenant_text, tenant_data
import os
import re
import pytest
from playwright.sync_api import expect
from pages.settings.profileSettingsPage import ProfileSettingsPage

pytestmark = [pytest.mark.ui, pytest.mark.readonly]


@pytest.fixture
def profile(readonly_page, review_origin):
    p = ProfileSettingsPage(readonly_page, review_origin)
    p.open_profile()
    return p


class TestProfileSettingsUI:
    def test_positive_heading(self, profile):
        expect(profile.heading).to_be_visible()

    @pytest.mark.parametrize('text', ['Manage your profile and the saved signature used for Risk Assessment approvals.', 'Profile Picture', 'Approval Signature', 'Reset Password', 'Change your password.'])
    def test_positive_section_text(self, profile, text):
        expect(profile.main.get_by_text(text, exact=True)).to_be_visible()

    @pytest.mark.parametrize('name', ProfileSettingsPage.PROFILE_FIELDS + ProfileSettingsPage.PASSWORD_FIELDS)
    def test_positive_field_visible(self, profile, name):
        expect(profile.field(name)).to_be_visible()

    @pytest.mark.parametrize('name,label', [('email','Email'), ('username','Username'), ('firstName','First Name'), ('lastName','Last Name'), ('oldPassword','Old Password'), ('password','New Password'), ('confirmPassword','Confirm Password')])
    def test_positive_field_label(self, profile, name, label):
        expect(profile.field_box(name).locator('label')).to_contain_text(label)

    @pytest.mark.parametrize('name', ProfileSettingsPage.PROFILE_FIELDS[1:] + ProfileSettingsPage.PASSWORD_FIELDS)
    def test_positive_required_indicator(self, profile, name):
        expect(profile.field_box(name)).to_have_class(re.compile(r'\breq\b'))

    @pytest.mark.parametrize('name', ['save_button', 'change_button'])
    def test_positive_action_visible(self, profile, name):
        expect(getattr(profile, name)).to_be_visible()

    def test_positive_sidebar_navigation(self, readonly_page, review_origin):
        p = ProfileSettingsPage(readonly_page, review_origin)
        p.open_from_sidebar('Profile Settings')
        expect(p.heading).to_be_visible()

    def test_positive_reload(self, profile):
        profile.page.reload(wait_until='domcontentloaded')
        expect(profile.heading).to_be_visible(timeout=30000)
        expect(profile.field('email')).not_to_have_value('', timeout=30000)


class TestProfileInformation:
    def test_negative_email_not_editable(self, profile):
        expect(profile.field('email')).to_be_disabled()

    def test_positive_email_matches_account(self, profile):
        expect(profile.field('email')).to_have_value(os.environ['TEST_EMAIL'], timeout=30000)

    @pytest.mark.parametrize('name', ProfileSettingsPage.PROFILE_FIELDS[1:])
    def test_positive_personal_field_editable(self, profile, name):
        expect(profile.field(name)).to_be_editable()

    @pytest.mark.parametrize('name', ProfileSettingsPage.PROFILE_FIELDS[1:])
    def test_positive_personal_field_populated(self, profile, name):
        expect(profile.field(name)).to_have_value(re.compile(r'\S'), timeout=30000)


class TestProfilePicture:
    def test_positive_picture_visible(self, profile):
        expect(profile.picture).to_be_visible()
        expect(profile.picture.locator('h4.temp-profile, img').filter(visible=True).first).to_be_visible()

    def test_positive_upload_control(self, profile):
        expect(profile.picture_input).to_have_count(1)
        expect(profile.picture_input).to_have_attribute('type', 'file')
        expect(profile.picture_input).to_be_enabled()

    def test_positive_supported_formats(self, profile):
        assert set(profile.picture_input.get_attribute('accept').split(',')) == {'.png','.jpg','.jpeg','.svg'}

    def test_positive_camera_icon(self, profile):
        profile.picture.hover()
        expect(profile.picture.locator('.fa-camera')).to_be_visible()

    def test_positive_file_chooser(self, profile):
        with profile.page.expect_file_chooser() as chooser:
            profile.picture.click()
        assert chooser.value.element.get_attribute('id') == 'profile'
        # Do not select a file.


class TestApprovalSignature:
    @pytest.fixture
    def signature_profile(self, profile):
        # This account-dependent section requires an existing signature.
        expect(profile.edit_signature).to_be_visible(timeout=30000)
        return profile

    def test_positive_signature_preview(self, signature_profile):
        expect(signature_profile.signature).to_be_visible()
        signature_profile.page.wait_for_function("() => { const i = document.querySelector('.signature-image'); return i && i.complete && i.naturalWidth > 0; }")

    def test_positive_edit_button_enabled(self, signature_profile):
        expect(signature_profile.edit_signature).to_be_enabled()

    def test_positive_signature_modal(self, signature_profile):
        p = signature_profile
        p.open_signature()
        expect(p.signature_modal.get_by_text('Draw or upload an image of your signature.', exact=True)).to_be_visible()
        expect(p.signature_modal.get_by_role('button', name='Add Signature', exact=True)).to_be_visible()
        p.close_signature('cancel')

    @pytest.mark.parametrize('tab', ['DRAW', 'UPLOAD'])
    def test_positive_signature_tab(self, signature_profile, tab):
        p = signature_profile
        p.open_signature()
        p.signature_tab(tab).click()
        expect(p.signature_tab(tab)).to_have_class(re.compile(r'\bactive\b'))
        p.close_signature('cancel')

    def test_positive_signature_canvas(self, signature_profile):
        p = signature_profile
        p.open_signature()
        p.signature_tab('DRAW').click()
        expect(p.signature_modal.locator('.signature-wrapper canvas')).to_be_visible()
        p.close_signature('cancel')

    @pytest.mark.parametrize('method', ['cancel', 'close'])
    def test_negative_signature_dismiss_preserves_preview(self, signature_profile, method):
        p = signature_profile
        expect(p.signature).to_be_visible()
        original = p.signature.get_attribute('src')
        assert original
        p.open_signature()
        p.close_signature(method)
        # Compare without including signature data in assertion output.
        assert p.signature.get_attribute('src') == original, 'Signature preview changed after dismissal.'


class TestPasswordUI:
    @pytest.mark.parametrize('name', ProfileSettingsPage.PASSWORD_FIELDS)
    def test_positive_password_masked(self, profile, name):
        expect(profile.field(name)).to_have_attribute('type', 'password')

    @pytest.mark.parametrize('name', ProfileSettingsPage.PASSWORD_FIELDS)
    def test_positive_password_visibility_toggle(self, profile, name):
        field = profile.field(name)
        # Never reveal an existing credential; use synthetic text only.
        field.fill('Synthetic9!')
        profile.toggle(name).click()
        expect(field).to_have_attribute('type', 'text')
        expect(field).to_have_value('Synthetic9!')
        profile.toggle(name).click()
        expect(field).to_have_attribute('type', 'password')
        field.clear()

    @pytest.mark.parametrize('index', range(4))
    def test_positive_password_hint_visible(self, profile, index):
        expect(profile.hint(index)).to_be_visible()

    @pytest.mark.parametrize('index', range(4))
    def test_negative_empty_password_hint(self, profile, index):
        profile.field('password').clear()
        expect(profile.hint(index)).to_have_class(re.compile(r'\bnot-valid\b'))

    @pytest.mark.parametrize('value,index,valid', [
        ('Abcde1!',0,False), ('Abcdef1!',0,False), ('Abcdefg1!',0,True),
        ('abcdefg1!',1,False), ('ABCDEFG1!',1,False), ('Abcdefg1!',1,True),
        ('Abcdefgh!',2,False), ('Abcdefg1!',2,True),
        ('Abcdefgh1',3,False), ('Abcdefg1!',3,True),
    ], ids=['length-7','length-8','length-9','no-upper','no-lower','mixed-case','no-number','with-number','no-special','with-special'])
    def test_password_requirement_boundary(self, profile, value, index, valid):
        profile.field('password').fill(value)
        hint = profile.hint(index)
        if valid:
            expect(hint).not_to_have_class(re.compile(r'\bnot-valid\b'))
        else:
            expect(hint).to_have_class(re.compile(r'\bnot-valid\b'))
        profile.field('password').clear()

    def test_negative_old_password_not_prepopulated(self, profile):
        # Do not use to_have_value here: failure output could expose a credential.
        assert not profile.field('oldPassword').input_value(), 'Old password unexpectedly prepopulated.'


class TestProfileSettingsSecurity:
    def test_negative_direct_access_without_login(self, browser, review_origin):
        context = browser.new_context()
        try:
            page = context.new_page()
            page.goto(review_origin + ProfileSettingsPage.PATH, wait_until='domcontentloaded')
            expect(page).to_have_url(re.compile(tenant_text(r'/nolimit/login/?(?:[?#].*)?$')), timeout=30000)
            expect(page.get_by_role('heading', name='Profile Settings', exact=True)).to_be_hidden()
        finally:
            context.close()

    def test_negative_access_after_logout(self, profile):
        page = profile.page

        login_url = re.compile(
            tenant_text(r'/nolimit/login/?(?:[?#].*)?$')
        )

        logout_button = page.locator('button[title="Logout"]')
        expect(logout_button).to_be_visible()
        logout_button.click()

        dialog = page.get_by_role(
            'dialog', name='Confirm Logout'
        )
        expect(dialog).to_be_visible()

        # Wait for the actual logout API response.
        with page.expect_response(
                lambda response: (
                        "/auth/logout" in response.url
                        and response.request.method == "POST"
                ),
                timeout=30000
        ) as logout_response:
            dialog.get_by_role(
                'button',
                name='Yes, Logout',
                exact=True
            ).click()

        response = logout_response.value
        assert response.ok, (
            f"Logout API failed: HTTP {response.status}"
        )
        response.finished()

        # Verify successful logout.
        expect(page).to_have_url(login_url, timeout=30000)

        expect(
            page.get_by_role('heading', name='Log in', exact=True)
        ).to_be_visible(timeout=30000)

        print("Logout completed successfully.")

        # Attempt to access the protected Profile Settings page.
        page.goto(
            profile.origin + profile.PATH,
            wait_until='domcontentloaded'
        )

        expect(page).to_have_url(login_url, timeout=30000)
        expect(profile.heading).to_be_hidden()

        print("Profile Settings access blocked after logout.")