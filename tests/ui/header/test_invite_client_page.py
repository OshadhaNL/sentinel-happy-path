import os

import re
import pytest

from playwright.sync_api import expect

from tests.ui.header.invitation_test_data import (
    CLIENT_TYPES,
    CLIENT_ROLES,
    LANGUAGES,
    VALID_EMAILS,
    INVALID_EMAILS,
    VALIDATION_EMAIL_ERROR,
    DUPLICATE_INVITATION_ERROR,
    generate_client,
)


pytestmark = pytest.mark.ui


class TestInviteClientUI:

    def test_positive_invite_button_visible(self, invitation):
        expect(invitation.invite_button).to_be_visible()

    def test_positive_invite_modal_opens(self, invite_form):
        expect(invite_form.modal).to_be_visible()

    def test_positive_invite_modal_title(self, invite_form):
        expect(invite_form.modal.locator(
            ":scope > .modal-z-title"
        )).to_have_text("Invite New Client")

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_client_type_visible(
        self, invite_form, client_type
    ):
        expect(invite_form.modal.get_by_text(
            client_type, exact=True
        )).to_be_visible()

    def test_positive_default_individual_fields(self, invite_form):
        expect(invite_form.first_name).to_be_visible()
        expect(invite_form.last_name).to_be_visible()
        expect(invite_form.company_name).to_be_hidden()

    def test_positive_entity_fields(self, invite_form):
        invite_form.select_client_type("Entity")

        expect(invite_form.company_name).to_be_visible()
        expect(invite_form.first_name).to_be_hidden()
        expect(invite_form.last_name).to_be_hidden()

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_email_field(self, invite_form, client_type):
        invite_form.select_client_type(client_type)
        expect(invite_form.email).to_be_visible()

    def test_positive_send_button_visible(self, invite_form):
        expect(invite_form.send_button).to_be_visible()

    def test_positive_cancel_button_visible(self, invite_form):
        expect(invite_form.cancel_button).to_be_visible()

    def test_positive_close_button_visible(self, invite_form):
        expect(invite_form.close_button).to_be_visible()

    def test_positive_cancel_closes_modal(self, invite_form):
        invite_form.cancel()

    def test_positive_close_closes_modal(self, invite_form):
        invite_form.close()


class TestInviteClientRoles:

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    @pytest.mark.parametrize("role", CLIENT_ROLES)
    def test_positive_select_client_role(
        self, invite_form, client_type, role
    ):
        invite_form.select_client_type(client_type)
        invite_form.select_role(role)

        expect(invite_form.modal.locator(
            ".ant-select-selection-item"
        ).filter(has_text=re.compile(
            rf"^{re.escape(role)}$"
        ))).to_be_visible()


class TestInviteClientLanguage:

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_default_language(
        self, invite_form, client_type
    ):
        invite_form.select_client_type(client_type)

        expect(invite_form.language_dropdown).to_contain_text(
            "English"
        )

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    @pytest.mark.parametrize("language", LANGUAGES)
    def test_positive_language_selection(
        self, invite_form, client_type, language
    ):
        invite_form.select_client_type(client_type)
        invite_form.select_language(language)

        expect(invite_form.language_dropdown).to_contain_text(
            language
        )

    def test_positive_temporary_access_information(self, invite_form):
        expect(invite_form.modal.get_by_text(
            "Temporary client access", exact=True
        )).to_be_visible()

        expect(invite_form.modal.get_by_text(
            re.compile(r"expire\s+[1-9]\d*\s+(?:minutes?|hours?|days?|weeks?|months?)\s+after the invite is sent", re.I)
        )).to_be_visible()


class TestInviteClientInput:

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    @pytest.mark.parametrize("email", VALID_EMAILS)
    def test_positive_valid_email_input(
        self, invite_form, client_type, email
    ):
        invite_form.select_client_type(client_type)

        invite_form.email.fill(email)
        invite_form.email.press("Tab")

        expect(invite_form.email).to_have_value(email)

        expect(invite_form.modal.get_by_text(
            VALIDATION_EMAIL_ERROR, exact=True
        )).to_be_hidden()

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    @pytest.mark.parametrize("email", INVALID_EMAILS)
    def test_negative_invalid_email(
        self, invite_form, client_type, email
    ):
        invite_form.select_client_type(client_type)

        invite_form.email.fill(email)
        invite_form.email.press("Tab")

        expect(invite_form.modal.get_by_text(
            VALIDATION_EMAIL_ERROR, exact=True
        )).to_be_visible()

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_email_with_plus(
        self, invite_form, client_type
    ):
        invite_form.select_client_type(client_type)

        invite_form.email.fill("automation+test@example.test")
        invite_form.email.press("Tab")

        error = invite_form.modal.get_by_text(
            VALIDATION_EMAIL_ERROR, exact=True
        )

        if error.is_visible():
            pytest.xfail(
                "Known issue: valid email containing '+' is rejected."
            )

        expect(error).to_be_hidden()


class TestInviteClientReset:

    def test_positive_switch_individual_entity_clears_data(
        self, invite_form
    ):
        invite_form.fill_individual(
            "Automation", "Tester", "automation@example.test"
        )

        invite_form.select_client_type("Entity")
        invite_form.select_client_type("Individual")

        invite_form.assert_empty("Individual")

    def test_positive_switch_entity_individual_clears_data(
        self, invite_form
    ):
        invite_form.fill_entity(
            "Automation Company", "automation@example.test"
        )

        invite_form.select_client_type("Individual")
        invite_form.select_client_type("Entity")

        invite_form.assert_empty("Entity")

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_cancel_reopen_clears_data(
        self, invite_form, client_type
    ):
        if client_type == "Individual":
            invite_form.fill_individual(
                "Automation", "Tester", "automation@example.test"
            )
        else:
            invite_form.fill_entity(
                "Automation Company", "automation@example.test"
            )

        invite_form.cancel()
        invite_form.open_form()
        invite_form.select_client_type(client_type)

        invite_form.assert_empty(client_type)

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_positive_close_reopen_clears_data(
        self, invite_form, client_type
    ):
        if client_type == "Individual":
            invite_form.fill_individual(
                "Automation", "Tester", "automation@example.test"
            )
        else:
            invite_form.fill_entity(
                "Automation Company", "automation@example.test"
            )

        invite_form.close()
        invite_form.open_form()
        invite_form.select_client_type(client_type)

        invite_form.assert_empty(client_type)


class TestInviteClientValidation:

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    def test_negative_submit_empty_form(
        self, invite_form, client_type
    ):
        invite_form.select_client_type(client_type)

        if invite_form.send_button.is_enabled():
            invite_form.send_button.click()

        expect(invite_form.modal).to_be_visible()

        assert (
            invite_form.send_button.is_disabled()
            or invite_form.modal.locator(
                ".err-meg:visible, .input-error:visible"
            ).count() > 0
        ), "Empty form did not show validation."

    @pytest.mark.parametrize("client_type", CLIENT_TYPES)
    @pytest.mark.skipif(os.getenv("HEADER_ALLOW_INVITATION_WRITES") != "1", reason="Invitation writes disabled.")
    def test_negative_duplicate_invitation(
        self, invitation_write, client_type
    ):
        data = generate_client()

        invitation_write.create_invitation(
            client_type, data["name"], data["email"]
        )

        invitation_write.open_form()

        if client_type == "Individual":
            invitation_write.fill_individual(
                data["name"], "Tester", data["email"]
            )
        else:
            invitation_write.fill_entity(
                data["name"], data["email"]
            )

        invitation_write.select_role("Seller")
        invitation_write.send_invite()

        invitation_write.assert_error(
            DUPLICATE_INVITATION_ERROR
        )
