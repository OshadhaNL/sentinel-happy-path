import re

from urllib.parse import (
    quote,
    urlsplit,
    urljoin,
)

from playwright.sync_api import Page, expect


class MailinatorPage:

    def __init__(
        self,
        page: Page,
        timeout=120000,
    ):

        self.page = page

        self.timeout = timeout

        self.base_url = "https://www.mailinator.com"

    # ==============================================
    # INBOX
    # ==============================================

    def open_inbox(self, email):

        inbox, domain = email.rsplit("@", 1)

        assert domain.lower() == "mailinator.com", (
            "Expected a Mailinator email address."
        )

        inbox_url = (
            f"{self.base_url}/v4/public/inboxes.jsp"
            f"?to={quote(inbox, safe='')}"
        )

        self.page.goto(
            inbox_url,
            wait_until="domcontentloaded",
            timeout=self.timeout,
        )

        print(f"Opened Mailinator inbox: {inbox}")

    def find_invitation_email(self, subject_pattern):

        pattern = re.compile(subject_pattern)

        # Provisional until actual inbox HTML is inspected.
        email_row = self.page.locator(
            "tr:visible"
        ).filter(
            has_text=pattern
        )

        expect(email_row.first).to_be_visible(
            timeout=self.timeout
        )

        return email_row.first

    def open_invitation_email(self, subject_pattern):

        email_row = self.find_invitation_email(
            subject_pattern
        )

        print(
            "Invitation email found:",
            email_row.inner_text(),
        )

        email_row.click()

    # ==============================================
    # EMAIL CONTENT
    # ==============================================

    def find_email_upload_link(self, button_pattern):

        pattern = re.compile(button_pattern)

        # First check the main page.
        link = self.page.get_by_role(
            "link",
            name=pattern,
        ).filter(visible=True)

        # Then check email-content frames.
        # Poll because the iframe may load asynchronously.
        import time

        deadline = time.monotonic() + (
            self.timeout / 1000
        )

        while time.monotonic() < deadline:

            if link.count() == 1:

                return link

            if link.count() > 1:

                raise AssertionError(
                    "Multiple matching Upload links found."
                )

            for frame in self.page.frames:

                if frame == self.page.main_frame:

                    continue

                frame_link = frame.get_by_role(
                    "link",
                    name=pattern,
                ).filter(visible=True)

                if frame_link.count() == 1:

                    return frame_link

                if frame_link.count() > 1:

                    raise AssertionError(
                        "Multiple Upload links found "
                        "inside email frame."
                    )

            self.page.wait_for_timeout(500)

        raise AssertionError(
            "Invitation Upload link was not found. "
            "Inspect the email HTML and iframe."
        )

    def open_client_portal(
        self,
        portal_page,
        button_pattern,
        allowed_hosts,
    ):

        upload_link = self.find_email_upload_link(
            button_pattern
        )

        href = upload_link.get_attribute("href")

        assert href, (
            "Invitation Upload link has no href."
        )

        target_url = urljoin(self.page.url, href)

        parsed_url = urlsplit(target_url)

        assert parsed_url.scheme == "https", (
            "Invitation link must use HTTPS."
        )

        assert parsed_url.hostname in allowed_hosts, (
            "Invitation URL is not an approved QA host."
        )

        # Navigate in a separate browser context so that
        # staff authentication is not shared with the client.
        portal_page.goto(
            target_url,
            wait_until="domcontentloaded",
            timeout=self.timeout,
        )

        final_url = urlsplit(portal_page.url)

        assert final_url.hostname in allowed_hosts, (
            "Client portal redirected outside approved hosts."
        )

        print("Client invitation portal opened.")

        return portal_page

    # ==============================================
    # CLIENT PORTAL
    # ==============================================

    def click_upload_docs(
        self,
        portal_page,
        button_pattern,
    ):

        pattern = re.compile(button_pattern)

        upload_button = portal_page.get_by_role(
            "button",
            name=pattern,
        ).or_(
            portal_page.get_by_role(
                "link",
                name=pattern,
            )
        ).filter(visible=True)

        expect(upload_button).to_have_count(
            1,
            timeout=self.timeout,
        )

        expect(upload_button).to_be_enabled()

        upload_button.click()

        print("Upload Docs clicked.")

    def assert_document_upload_screen(
        self,
        portal_page,
        screen_selector,
    ):

        assert screen_selector, (
            "Configure the document upload screen selector "
            "after inspecting the actual client portal."
        )

        expect(
            portal_page.locator(screen_selector)
        ).to_be_visible(
            timeout=self.timeout
        )

        print("Document upload screen verified.")