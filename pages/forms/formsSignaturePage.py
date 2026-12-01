import re

from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class FormsSignaturePage(FormsCommonPage):

    @property
    def signatures_section(self):
        return self.part(9)

    @property
    def client_signature_boxes(self):
        return self.signatures_section.locator(
            ".header-box"
        ).filter(
            has=self.page.locator(
                ".header-box-label",
                has_text=re.compile(
                    r"^\s*Client\s+\d+\s*$"
                ),
            )
        )

    @property
    def signature_modal(self):
        return self.page.locator(
            ".modal-z:visible"
        ).filter(
            has=self.page.get_by_role(
                "button",
                name="Save signature",
                exact=True,
            )
        )

    @property
    def signature_canvas(self):
        return self.signature_modal.locator(
            "canvas:visible"
        )

    @property
    def save_signature_button(self):
        return self.signature_modal.get_by_role(
            "button",
            name="Save signature",
            exact=True,
        )

    @property
    def close_signature_button(self):
        return self.signature_modal.locator(
            "button.modal-z-close"
        )

    def client_signature_box(self, number=1):
        return self.box(
            self.signatures_section,
            f"Client {number}",
        )

    def agent_signature_box(self):
        return self.box(
            self.signatures_section,
            "Agent",
        )

    def signature_control(self, scope):
        return scope.get_by_text(
            "Click to add signature",
            exact=True,
        )

    def fill_client_full_name(self, name, number=1):
        self.fill_field(
            self.client_signature_box(number),
            "Full name",
            name,
        )

    def fill_agent_full_name(self, name):
        self.fill_field(
            self.agent_signature_box(),
            "Full name",
            name,
        )

    def set_client_signature_date(self, value, number=1):
        self.set_date(
            self.client_signature_box(number),
            "Date",
            value,
        )

    def set_agent_signature_date(self, value):
        self.set_date(
            self.agent_signature_box(),
            "Date",
            value,
        )

    def open_signature_modal(self, scope):
        control = self.signature_control(scope)

        expect(control).to_be_visible()

        control.click()

        expect(
            self.signature_modal
        ).to_be_visible()

        expect(
            self.signature_canvas
        ).to_be_visible()

    def open_agent_signature(self):
        self.open_signature_modal(
            self.agent_signature_box()
        )

    def open_client_signature(self, number=1):
        self.open_signature_modal(
            self.client_signature_box(number)
        )

    def draw_test_signature(self):
        canvas = self.signature_canvas

        expect(canvas).to_be_visible()

        canvas.scroll_into_view_if_needed()

        bounds = canvas.bounding_box()

        assert bounds, "Signature canvas not available"

        x = bounds["x"]
        y = bounds["y"]
        width = bounds["width"]
        height = bounds["height"]

        assert width > 0
        assert height > 0

        before = canvas.evaluate(
            "canvas => canvas.toDataURL()"
        )

        points = (
            (0.15, 0.65),
            (0.23, 0.30),
            (0.31, 0.70),
            (0.40, 0.35),
            (0.48, 0.60),
            (0.58, 0.40),
            (0.70, 0.65),
            (0.82, 0.45),
        )

        first_x, first_y = points[0]

        self.page.mouse.move(
            x + width * first_x,
            y + height * first_y,
        )

        self.page.mouse.down()

        try:
            for point_x, point_y in points[1:]:
                self.page.mouse.move(
                    x + width * point_x,
                    y + height * point_y,
                    steps=8,
                )
        finally:
            self.page.mouse.up()

        after = canvas.evaluate(
            "canvas => canvas.toDataURL()"
        )

        assert before != after, (
            "Drawing did not change the signature canvas"
        )

    def save_signature(self):
        expect(
            self.save_signature_button
        ).to_be_enabled()

        self.save_signature_button.click()

        expect(
            self.signature_modal
        ).to_be_hidden(timeout=30000)

    def close_signature_modal(self):
        self.close_signature_button.click()

        expect(
            self.signature_modal
        ).to_be_hidden()

    def add_agent_test_signature(self):
        self.open_agent_signature()
        self.draw_test_signature()
        self.save_signature()

    def add_client_test_signature(self, number=1):
        self.open_client_signature(number)
        self.draw_test_signature()
        self.save_signature()

    def fill_schedules_and_attachments(self, value):
        self.fill_field(
            self.signatures_section,
            "Schedules and attachments",
            value,
        )

    def assert_signature_warning(self):
        expect(
            self.signatures_section
        ).to_contain_text(
            "The client is advised to seek "
            "independent legal advice"
        )

    def assert_client_signature_count(self, count):
        expect(
            self.client_signature_boxes
        ).to_have_count(count)

    def assert_agent_signature_fields(self):
        scope = self.agent_signature_box()

        self.assert_field_visible(
            scope, "Full name"
        )

        expect(
            self.signature_control(scope)
        ).to_be_visible()

        expect(
            self.date_input(scope, "Date")
        ).to_be_visible()