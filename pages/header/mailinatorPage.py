import time

from urllib.parse import urlsplit, quote

from playwright.sync_api import Page, expect


class MailinatorPage:

    SUBJECT = "Your Temporary Access Invitation"

    def __init__(self, page: Page):
        self.page = page

    def open_inbox(self, email):
        inbox = email.split("@")[0]

        assert email.endswith("@mailinator.com")

        print(f"Opening Mailinator inbox: {inbox}")
        self.page.goto(
            "https://www.mailinator.com/v4/public/inboxes.jsp"
            f"?to={quote(inbox)}",
            wait_until="domcontentloaded"
        )

        if self.page.get_by_text(
                "You are being rate limited",
                exact=False
        ).first.is_visible():
            raise AssertionError(
                "Mailinator access is temporarily rate limited."
            )

    def wait_for_invitation(self, timeout=600):
        start = time.monotonic()
        deadline = start + timeout
        last_log = -30

        message = self.page.get_by_text(
            self.SUBJECT,
            exact=True
        ).first

        print("Waiting for invitation email...")
        print(f"Maximum waiting time: {timeout} seconds.")

        while time.monotonic() < deadline:

            # Detect Mailinator rate limiting.
            rate_limit = self.page.get_by_text(
                "You are being rate limited",
                exact=False
            )

            if rate_limit.first.is_visible():
                raise AssertionError(
                    "Mailinator rate limit detected. "
                    "Stop execution and wait until "
                    "Mailinator restores access."
                )

            # Check whether the invitation has arrived.
            if message.is_visible():
                message.click()

                elapsed = int(time.monotonic() - start)

                print(
                    f"Invitation email received "
                    f"after {elapsed} seconds."
                )

                return

            elapsed = int(time.monotonic() - start)

            if elapsed - last_log >= 30:
                print(
                    f"Waiting for invitation email... "
                    f"{elapsed}/{timeout} seconds."
                )

                last_log = elapsed

            self.page.wait_for_timeout(5000)

        raise AssertionError(
            f"Invitation email was not received "
            f"within {timeout} seconds."
        )

    def find_email_link(self, email, client_type):
        deadline = time.monotonic() + 30

        expected_text = (
            "Complete your Entity onboarding"
            if client_type == "Entity"
            else "Complete your onboarding"
        )

        while time.monotonic() < deadline:
            for frame in self.page.frames:
                link = frame.get_by_role(
                    "link",
                    name="Open Temporary Login",
                    exact=True
                )

                if link.count() == 1 and link.is_visible():

                    expect(frame.get_by_text(
                        email, exact=False
                    ).first).to_be_visible()

                    expect(frame.get_by_text(
                        expected_text, exact=False
                    ).first).to_be_visible()

                    href = link.get_attribute("href")

                    assert href, "Temporary login URL is missing."

                    return href

            self.page.wait_for_timeout(500)

        raise AssertionError(
            "Open Temporary Login link was not found."
        )

    def open_temporary_login(
        self, client_page, email, client_type, origin
    ):
        self.open_inbox(email)
        self.wait_for_invitation()

        href = self.find_email_link(email, client_type)

        target = urlsplit(href)
        allowed = urlsplit(origin)

        assert target.scheme == "https"
        assert target.netloc == allowed.netloc, (
            "Invitation link does not point to the QA application."
        )

        client_page.goto(
            href, wait_until="domcontentloaded",
            timeout = 90000
        )

        print("Temporary client login opened successfully.")
