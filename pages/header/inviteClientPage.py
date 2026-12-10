from config.tenant_loader import tenant_text, tenant_data
import re
import time

from playwright.sync_api import Page, expect


class InviteClientPage:

    def __init__(self, page: Page, origin: str):
        self.page = page
        self.origin = origin

        self.main = page.locator("main")

        self.invite_button = page.locator("nav.navbar button:has(i.fa-user-plus)")

        self.modal = page.locator(
            ".modal-z-card:visible"
        ).filter(
            has=page.locator(".modal-z-title").get_by_text(
                "Invite New Client", exact=True
            )
        )

        self.first_name = self.modal.get_by_placeholder(
            "Enter first name", exact=True
        )

        self.last_name = self.modal.get_by_placeholder(
            "Enter last name", exact=True
        )

        self.company_name = self.modal.get_by_placeholder(
            "Enter company name", exact=True
        )

        self.email = self.modal.get_by_placeholder(
            "Enter email address", exact=True
        )

        self.send_button = self.modal.get_by_role(
            "button", name="Send Invite", exact=True
        )

        self.cancel_button = self.modal.get_by_role(
            "button", name="Cancel", exact=True
        )

        self.close_button = self.modal.locator(
            ":scope > button.modal-z-close"
        )

        self.language_dropdown = self.modal.locator(".input-box").filter(
            has=page.locator('label[for="endUserLanguage"]')
        ).locator(".ant-select")

        self.options = page.locator(
            ".ant-select-dropdown:visible "
            ".ant-select-item-option-content"
        )

    @property
    def role_dropdown(self):
        return self.modal.locator(".input-box").filter(
            has=self.page.locator('label[for="individualType"], label[for="customerRole"]')
        ).locator(".ant-select:visible")

    def open(self):
        assert self.origin.rstrip("/") == tenant_text("https://sentinel-austrac-qa.northlark.com")
        self.page.goto(self.origin + tenant_text("/nolimit/app/home"), wait_until="domcontentloaded")
        expect(self.main.get_by_role("heading", name="Welcome", exact=True)).to_be_visible(timeout=30000)
        expect(self.invite_button).to_be_visible()

    def open_form(self):
        self.invite_button.click()
        expect(self.modal).to_be_visible()
        expect(self.email).to_be_visible()

    def select_client_type(self, client_type):
        self.modal.get_by_text(
            client_type, exact=True
        ).click()

        if client_type == "Individual":
            expect(self.first_name).to_be_visible()
        else:
            expect(self.company_name).to_be_visible()

    def fill_individual(self, first_name, last_name, email):
        self.select_client_type("Individual")
        self.first_name.fill(first_name)
        self.last_name.fill(last_name)
        self.email.fill(email)

    def fill_entity(self, company_name, email):
        self.select_client_type("Entity")
        self.company_name.fill(company_name)
        self.email.fill(email)

    def select_role(self, role):
        self.role_dropdown.locator(".ant-select-selector").click()
        self.options.filter(has_text=re.compile(rf"^\s*{re.escape(role)}\s*$")).click()

    def select_language(self, language):
        self.language_dropdown.locator(".ant-select-selector").click()
        self.options.filter(has_text=re.compile(rf"^\s*{re.escape(language)}\s*$")).click()

    def send_invite(self):
        expect(self.send_button).to_be_enabled()
        self.send_button.click()

    def assert_success(self):
        expect(self.page.get_by_text(
            "Invite email sent successfully", exact=True
        )).to_be_visible(timeout=30000)

        expect(self.modal).to_be_hidden()

    def assert_error(self, message):
        expect(self.page.get_by_text(
            message, exact=True
        ).filter(visible=True).first).to_be_visible(
            timeout=30000
        )

    def cancel(self):
        self.cancel_button.click()
        expect(self.modal).to_be_hidden()

    def close(self):
        self.close_button.click()
        expect(self.modal).to_be_hidden()

    def assert_empty(self, client_type):
        expect(self.email).to_have_value("")

        if client_type == "Individual":
            expect(self.first_name).to_have_value("")
            expect(self.last_name).to_have_value("")
        else:
            expect(self.company_name).to_have_value("")

    def create_invitation(self, client_type, name, email):

        assert client_type in ("Individual", "Entity"), (
            f"Invalid client type: {client_type}"
        )

        assert name and name.strip(), "Client name cannot be empty."
        assert email and email.strip(), "Email cannot be empty."

        self.open()
        self.open_form()

        self.select_client_type(client_type)

        print(f"Client type selected: {client_type}")

        self.page.wait_for_timeout(1000)

        selected_role = self.role_dropdown.locator(
            ".ant-select-selection-item"
        )

        for attempt in range(1, 4):

            print(f"Preparing invitation form: attempt {attempt}/3")

            try:

                # Select the role if it is not already selected.
                if (
                    selected_role.count() != 1
                    or selected_role.inner_text().strip() != "Seller"
                ):

                    self.select_role("Seller")

                expect(selected_role).to_have_text(
                    "Seller", timeout=10000
                )

                print("Customer role selected: Seller")

                # Fill the client information.
                if client_type == "Individual":

                    expect(self.first_name).to_be_editable(
                        timeout=30000
                    )

                    expect(self.last_name).to_be_editable(
                        timeout=30000
                    )

                    self.first_name.fill(name)
                    self.last_name.fill("Tester")

                else:

                    expect(self.company_name).to_be_editable(
                        timeout=30000
                    )

                    self.company_name.fill(name)

                # Fill the email.
                expect(self.email).to_be_editable(
                    timeout=30000
                )

                self.email.fill(email)
                self.email.press("Tab")

                self.page.wait_for_timeout(1000)

                # Restore the role if the form has reset it.
                if (
                    selected_role.count() != 1
                    or selected_role.inner_text().strip() != "Seller"
                ):

                    print(
                        "Client role was reset. "
                        "Selecting Seller again..."
                    )

                    self.select_role("Seller")

                    expect(selected_role).to_have_text(
                        "Seller", timeout=10000
                    )

                self.page.wait_for_timeout(1000)

                # Verify all fields after the final role selection.
                if client_type == "Individual":

                    expect(self.first_name).to_have_value(
                        name, timeout=5000
                    )

                    expect(self.last_name).to_have_value(
                        "Tester", timeout=5000
                    )

                    print(f"First name verified: {name}")
                    print("Last name verified: Tester")

                else:

                    expect(self.company_name).to_have_value(
                        name, timeout=5000
                    )

                    print(f"Company name verified: {name}")

                expect(self.email).to_have_value(
                    email, timeout=5000
                )

                print(f"Email verified: {email}")

                expect(selected_role).to_have_text(
                    "Seller", timeout=5000
                )

                print("Seller role verified successfully.")

                expect(self.send_button).to_be_visible()
                expect(self.send_button).to_be_enabled()

                print("Required invitation fields verified.")

                break

            except AssertionError:

                if attempt == 3:
                    raise

                print(
                    "Invitation form values changed. "
                    f"Retrying ({attempt}/3)..."
                )

                self.page.wait_for_timeout(1000)

        # Submit only once to prevent duplicate invitations.
        print("Clicking Send Invite...")

        self.send_invite()
        self.assert_success()

        print("Invitation sent successfully.")

    def find_pending_record(
        self,
        client_name,
        status,
        timeout=90,
        reference=None
    ):

        deadline = time.monotonic() + timeout

        search_value = reference or client_name
        last_rows = []

        print(f"Searching Pending Onboarding: {search_value}")
        print(f"Expected client name: {client_name}")
        print(f"Expected status: {status}")

        while time.monotonic() < deadline:

            self.page.goto(
                self.origin + tenant_text("/nolimit/app/onboarding"),
                wait_until="domcontentloaded"
            )

            self.main.get_by_text(
                "Pending Onboarding",
                exact=True
            ).click()

            search = self.main.get_by_placeholder(
                "Search by Reference ID or Client name",
                exact=True
            )

            expect(search).to_be_visible(timeout=30000)

            search.fill(search_value)

            search_box = self.main.locator(
                ".search-box-z"
            ).filter(
                has=self.page.get_by_placeholder(
                    "Search by Reference ID or Client name",
                    exact=True
                )
            )

            search_box.locator("button.search-btn").click()

            rows = self.main.locator("tbody tr.ant-table-row")

            if reference:

                row = rows.filter(
                    has=self.page.get_by_role(
                        "cell",
                        name=reference,
                        exact=True
                    )
                )

            else:

                row = rows.filter(
                    has=self.page.get_by_role(
                        "cell",
                        name=client_name,
                        exact=True
                    )
                )

            try:

                expect(row).to_have_count(
                    1,
                    timeout=8000
                )

                expect(row).to_be_visible()

            except AssertionError:

                last_rows = self.main.locator(
                    "tbody tr"
                ).all_inner_texts()

                print(f"Visible rows: {last_rows[:3]}")

                self.page.wait_for_timeout(2000)

                continue

            cells = row.get_by_role("cell")

            expect(cells).to_have_count(7)

            actual_reference = cells.nth(0).inner_text().strip()
            actual_name = cells.nth(1).inner_text().strip()
            actual_type = cells.nth(2).inner_text().strip()
            actual_status = cells.nth(3).inner_text().strip()

            print(f"Client reference: {actual_reference}")
            print(f"Client name: {actual_name}")
            print(f"Client type: {actual_type}")
            print(f"Current status: {actual_status}")

            assert actual_reference.startswith("SENTINEL")

            if reference:

                assert actual_reference == reference, (
                    "Client reference mismatch."
                )

            assert actual_name == client_name, (
                f"Expected name: {client_name}; "
                f"Actual name: {actual_name}"
            )

            if actual_status != status:

                last_rows = row.all_inner_texts()

                self.page.wait_for_timeout(2000)

                continue

            print("Pending Onboarding record verified.")

            return actual_reference, row

        raise AssertionError(
            f"Pending record verification failed. "
            f"Search: {search_value}; "
            f"Expected name: {client_name}; "
            f"Expected status: {status}; "
            f"Last visible rows: {last_rows[:3]}"
        )