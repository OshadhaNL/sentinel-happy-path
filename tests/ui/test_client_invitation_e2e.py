import os
import re

import pytest

from playwright.sync_api import expect

from pages.login.loginPage import LoginPage
from pages.header.headerPage import HeaderPage
from pages.mailinatorPage import MailinatorPage

from tests.ui.header_test_data import (
    ALLOW_INVITATION_WRITES,
    ENABLE_MAILINATOR_E2E,
    MAILINATOR_TIMEOUT,
    CLIENT_TYPES,
    TEST_FIRST_NAME,
    TEST_LAST_NAME,
    TEST_COMPANY_NAME,
    TEST_CLIENT_ROLE,
    INVITATION_EMAIL_SUBJECT_PATTERN,
    EMAIL_UPLOAD_BUTTON_PATTERN,
    PORTAL_UPLOAD_DOCS_PATTERN,
    ALLOWED_CLIENT_PORTAL_HOSTS,
    DOCUMENT_UPLOAD_SCREEN_SELECTOR,
    generate_mailinator_email,
)


pytestmark = [
    pytest.mark.ui,

    pytest.mark.skipif(
        not ALLOW_INVITATION_WRITES,
        reason=(
            "Invitation writes disabled in "
            "header_test_data.py."
        ),
    ),
]


# ==================================================
# FIXTURES
# ==================================================

@pytest.fixture
def invitation_header(page, base_url):

    email = os.getenv("TEST_EMAIL")

    password = os.getenv("TEST_PASSWORD")

    assert email, "TEST_EMAIL is required."

    assert password, "TEST_PASSWORD is required."

    login = LoginPage(page)

    login.open(base_url)

    login.enter_email(email)

    login.enter_password(password)

    login.click_login()

    expect(page).to_have_url(
        re.compile(r".*/nolimit/app/home/?$"),
        timeout=60000,
    )

    obj = HeaderPage(page)

    obj.assert_loaded()

    return obj


@pytest.fixture
def mailinator(browser):

    context = browser.new_context()

    page = context.new_page()

    obj = MailinatorPage(
        page,
        timeout=MAILINATOR_TIMEOUT,
    )

    yield obj

    context.close()


@pytest.fixture
def client_portal(browser):

    context = browser.new_context()

    page = context.new_page()

    yield page

    context.close()


# ==================================================
# INVITATION HELPER
# ==================================================

def create_invitation(
    header,
    client_type,
    email,
    language="English",
):

    header.open_invitation()

    if client_type == "Individual":

        header.fill_individual(
            first_name=TEST_FIRST_NAME,
            last_name=TEST_LAST_NAME,
            email=email,
            role=TEST_CLIENT_ROLE,
            language=language,
        )

    elif client_type == "Entity":

        header.fill_entity(
            company_name=TEST_COMPANY_NAME,
            email=email,
            role=TEST_CLIENT_ROLE,
            language=language,
        )

    else:

        raise ValueError(
            f"Unsupported client type: {client_type}"
        )

    header.submit_invitation()


# ==================================================
# SUCCESSFUL INVITATION CREATION
# ==================================================

class TestClientInvitationCreation:

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_client_invitation_creation(
        self,
        invitation_header,
        client_type,
    ):

        email = generate_mailinator_email(
            client_type
        )

        create_invitation(
            invitation_header,
            client_type,
            email,
        )

        invitation_header.assert_invitation_success()

        print(
            f"{client_type} invitation created: {email}"
        )


# ==================================================
# DUPLICATE EMAIL VALIDATION
# ==================================================

class TestClientInvitationDuplicateEmail:

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_negative_duplicate_invitation_email(
        self,
        invitation_header,
        client_type,
    ):

        email = generate_mailinator_email(
            client_type
        )

        # Create the initial invitation.
        create_invitation(
            invitation_header,
            client_type,
            email,
        )

        invitation_header.assert_invitation_success()

        # Close the modal if it remains open.
        if invitation_header.invite_modal.is_visible():

            invitation_header.cancel_invitation()

        # Attempt to create another invitation using
        # exactly the same email address.
        create_invitation(
            invitation_header,
            client_type,
            email,
        )

        invitation_header.assert_duplicate_email_error()

        print("Duplicate invitation email rejected.")


# ==================================================
# MAILINATOR EMAIL DELIVERY
# ==================================================

@pytest.mark.skipif(
    not ENABLE_MAILINATOR_E2E,
    reason="Mailinator locators not yet verified.",
)
class TestClientInvitationEmailDelivery:

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_client_invitation_email_received(
        self,
        invitation_header,
        mailinator,
        client_type,
    ):

        email = generate_mailinator_email(
            client_type
        )

        create_invitation(
            invitation_header,
            client_type,
            email,
        )

        invitation_header.assert_invitation_success()

        mailinator.open_inbox(email)

        mailinator.open_invitation_email(
            INVITATION_EMAIL_SUBJECT_PATTERN
        )

        upload_link = mailinator.find_email_upload_link(
            EMAIL_UPLOAD_BUTTON_PATTERN
        )

        expect(upload_link).to_be_visible()

        print(
            f"Invitation email received for {client_type}."
        )


# ==================================================
# CLIENT PORTAL END-TO-END
# ==================================================

@pytest.mark.skipif(
    not ENABLE_MAILINATOR_E2E,
    reason="Mailinator locators not yet verified.",
)
class TestClientInvitationPortal:

    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_client_invitation_portal_opens(
        self,
        invitation_header,
        mailinator,
        client_portal,
        client_type,
    ):

        email = generate_mailinator_email(
            client_type
        )

        create_invitation(
            invitation_header,
            client_type,
            email,
        )

        invitation_header.assert_invitation_success()

        mailinator.open_inbox(email)

        mailinator.open_invitation_email(
            INVITATION_EMAIL_SUBJECT_PATTERN
        )

        portal = mailinator.open_client_portal(
            client_portal,
            EMAIL_UPLOAD_BUTTON_PATTERN,
            ALLOWED_CLIENT_PORTAL_HOSTS,
        )

        upload_docs = portal.get_by_role(
            "button",
            name=re.compile(
                PORTAL_UPLOAD_DOCS_PATTERN
            ),
        ).or_(
            portal.get_by_role(
                "link",
                name=re.compile(
                    PORTAL_UPLOAD_DOCS_PATTERN
                ),
            )
        ).filter(visible=True)

        expect(upload_docs).to_be_visible(
            timeout=MAILINATOR_TIMEOUT
        )

        print("Client portal Upload Docs available.")

    @pytest.mark.skipif(
        not DOCUMENT_UPLOAD_SCREEN_SELECTOR,
        reason="Document upload screen selector unconfirmed.",
    )
    @pytest.mark.parametrize(
        "client_type",
        CLIENT_TYPES,
    )
    def test_positive_client_invitation_upload_docs(
        self,
        invitation_header,
        mailinator,
        client_portal,
        client_type,
    ):

        email = generate_mailinator_email(
            client_type
        )

        create_invitation(
            invitation_header,
            client_type,
            email,
        )

        invitation_header.assert_invitation_success()

        mailinator.open_inbox(email)

        mailinator.open_invitation_email(
            INVITATION_EMAIL_SUBJECT_PATTERN
        )

        portal = mailinator.open_client_portal(
            client_portal,
            EMAIL_UPLOAD_BUTTON_PATTERN,
            ALLOWED_CLIENT_PORTAL_HOSTS,
        )

        mailinator.click_upload_docs(
            portal,
            PORTAL_UPLOAD_DOCS_PATTERN,
        )

        mailinator.assert_document_upload_screen(
            portal,
            DOCUMENT_UPLOAD_SCREEN_SELECTOR,
        )

        print(
            f"{client_type} invitation E2E completed."
        )