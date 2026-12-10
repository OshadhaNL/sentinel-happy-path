import re

from playwright.sync_api import expect

from pages.forms.formsPage import FormsPage


class FormsCommonPage(FormsPage):

    PARTS = tuple(range(1, 11))

    FIELD_SELECTOR = (
        'input:not([type="hidden"])'
        ':not([type="radio"])'
        ':not([type="checkbox"])'
        ':not([type="search"]), textarea'
    )

    @staticmethod
    def exact_text(value: str):
        parts = []

        for character in value.strip():
            if character.isspace():
                parts.append(r"\s+")
            elif character in "-–—":
                parts.append(r"[-–—]")
            else:
                parts.append(re.escape(character))

        return re.compile(
            r"^\s*" + "".join(parts) + r"\s*\*?\s*$",
            re.IGNORECASE,
        )

    @property
    def form_container(self):
        return self.main.locator(".kyc-form:visible")

    @property
    def form_header(self):
        return self.form_container.locator(".form-header")

    @property
    def form_title(self):
        return self.form_header.locator("h2")

    @property
    def form_description(self):
        return self.form_header.locator("h4")

    @property
    def government_logo(self):
        return self.form_container.get_by_alt_text(
            "Queensland Government",
            exact=True,
        )

    @property
    def region_select(self):
        return self.field_container(
            self.main,
            "Region",
        ).locator(".ant-select")

    @property
    def form6_tab(self):
        return self.form_tab("Form 6")

    @property
    def form6a_tab(self):
        return self.form_tab("Form 6A")

    def form_tab(self, form_type):
        return self.main.locator(".tab-z-option").filter(
            has=self.page.get_by_text(
                form_type,
                exact=True,
            )
        )

    def assert_form_loaded(self):
        expect(self.back_to_forms).to_be_visible(
            timeout=30000
        )

        expect(self.form_container).to_be_visible()
        expect(self.form_header).to_be_visible()
        expect(self.form_title).to_be_visible()

    def select_form_type(self, form_type: str):
        form_type = " ".join(form_type.split())

        if form_type not in ("Form 6", "Form 6A"):
            raise ValueError(f"Unsupported form type: {form_type}")

        form_number = form_type.split()[-1]

        form_tab = self.page.locator(".tab-z-option").filter(
            has_text=re.compile(
                rf"^\s*Form\s+{re.escape(form_number)}\s*$"
            )
        )

        expect(form_tab).to_have_count(1)
        expect(form_tab).to_be_visible()

        # Select the requested form if it is not already active.
        if "active" not in (form_tab.get_attribute("class") or "").split():
            form_tab.click()

        # Verify that the requested tab is active.
        expect(form_tab).to_have_class(
            re.compile(r"\bactive\b"),
            timeout=10000,
        )

        # Verify that the correct form is displayed.
        expect(self.form_title).to_be_visible(timeout=10000)

        expect(self.form_title).to_have_text(
            re.compile(
                rf"^\s*Property\s+occupations\s+Form\s+"
                rf"{re.escape(form_number)}\s*$",
                re.IGNORECASE,
            ),
            timeout=10000,
        )

    def selected_form_type(self):
        title = self.form_title.inner_text()

        if re.search(r"Form\s+6A\s*$", title):
            return "Form 6A"

        if re.search(r"Form\s+6\s*$", title):
            return "Form 6"

        raise AssertionError(
            f"Unknown form type: {title}"
        )

    def part(self, number):
        heading = self.form_container.locator(
            ".section-header h6",
            has_text=re.compile(
                rf"^\s*Part\s+{number}\s*[—–-]"
            ),
        )

        section = heading.locator(
            "xpath=ancestor::section[1]"
        )

        expect(section).to_have_count(1)

        return section

    def part_heading(self, number):
        return self.part(number).locator(
            ".section-header h6"
        )

    def assert_all_parts(self):
        for number in self.PARTS:
            expect(
                self.part_heading(number)
            ).to_be_visible()

    def box(self, scope, title):
        box = scope.locator(".header-box").filter(
            has=self.page.locator(
                ".header-box-label",
                has_text=self.exact_text(title),
            )
        )

        expect(box).to_have_count(1)

        return box

    def section_box(self, part_number, section_number):
        scope = self.part(part_number)

        box = scope.locator(".header-box").filter(
            has=self.page.locator(
                ".header-box-label",
                has_text=re.compile(
                    rf"^\s*Section\s+{section_number}"
                    r"\s*[—–-]"
                ),
            )
        )

        expect(box).to_have_count(1)

        return box

    def field_label(self, scope, label, index=0):
        labels = scope.locator("label").filter(
            has_text=self.exact_text(label)
        )

        expect(labels.nth(index)).to_be_visible()

        return labels.nth(index)

    def field_container(self, scope, label, index=0):
        return self.field_label(
            scope, label, index
        ).locator("xpath=..")

    def field(self, scope, label, index=0):
        container = self.field_container(
            scope, label, index
        )

        control = container.locator(
            self.FIELD_SELECTOR
        ).filter(visible=True)

        expect(control).to_have_count(1)

        return control

    def assert_field_visible(self, scope, label, index=0):
        expect(
            self.field(scope, label, index)
        ).to_be_visible()

    def fill_field(self, scope, label, value, index=0):
        control = self.field(scope, label, index)

        expect(control).to_be_editable()

        control.fill(str(value))

        expect(control).to_have_value(str(value))

    def clear_field(self, scope, label, index=0):
        self.fill_field(
            scope, label, "", index
        )

    def field_value(self, scope, label, index=0):
        return self.field(
            scope, label, index
        ).input_value()

    def assert_required_indicator(
        self, scope, label, index=0
    ):
        element = self.field_label(
            scope, label, index
        )

        expect(element).to_contain_text("*")

    def segmented_inputs(self, scope, label, index=0):
        return self.field_container(
            scope, label, index
        ).locator('input:visible')

    def fill_segmented(
        self, scope, label, value, index=0
    ):
        value = str(value)

        inputs = self.segmented_inputs(
            scope, label, index
        )

        count = inputs.count()

        assert count == len(value), (
            f"{label}: expected {count} characters, "
            f"received {len(value)}"
        )

        for position, character in enumerate(value):
            inputs.nth(position).fill(character)

        assert self.segmented_value(
            scope, label, index
        ) == value

    def segmented_value(self, scope, label, index=0):
        inputs = self.segmented_inputs(
            scope, label, index
        )

        return "".join(
            inputs.nth(i).input_value()
            for i in range(inputs.count())
        )

    def clear_segmented(self, scope, label):
        inputs = self.segmented_inputs(scope, label)

        expect(inputs.first).to_be_visible()

        for index in reversed(range(inputs.count())):
            field = inputs.nth(index)

            field.click()
            field.press("Control+a")
            field.press("Backspace")

        for index in range(inputs.count()):
            expect(inputs.nth(index)).to_have_value("")

    def assert_segmented_count(
        self, scope, label, count, index=0
    ):
        expect(
            self.segmented_inputs(
                scope, label, index
            )
        ).to_have_count(count)

    def dropdown(self, scope, label, index=0):
        select = self.field_container(
            scope, label, index
        ).locator(".ant-select")

        expect(select).to_have_count(1)

        return select

    @property
    def visible_dropdown(self):
        return self.page.locator(
            ".ant-select-dropdown:visible"
        )

    @property
    def dropdown_options(self):
        return self.visible_dropdown.locator(
            ".ant-select-item-option"
        )

    def select_dropdown(self, select, value):
        expect(select).to_be_visible()

        select.click()

        expect(self.visible_dropdown).to_be_visible()

        option = self.dropdown_options.filter(
            has_text=self.exact_text(value)
        )

        expect(option).to_have_count(1)
        expect(option).to_be_visible()

        option.click()

        expect(
            select.locator(".ant-select-selection-item")
        ).to_have_text(value)

    def dropdown_values(self, select):
        select.click()

        expect(self.visible_dropdown).to_be_visible()
        expect(self.dropdown_options.first).to_be_visible()

        values = [
            text.strip()
            for text in self.dropdown_options.all_inner_texts()
        ]

        self.page.keyboard.press("Escape")

        return values

    def selected_dropdown_value(self, select):
        return select.locator(
            ".ant-select-selection-item"
        ).inner_text().strip()

    def select_region(self, region):
        self.select_dropdown(
            self.region_select, region
        )

    def checkbox(self, scope, label):
        control = scope.get_by_role(
            "checkbox", name=label, exact=True
        )

        expect(control).to_have_count(1)

        return control

    def set_checkbox(self, scope, label, checked=True):
        control = self.checkbox(scope, label)

        control.set_checked(checked)

        if checked:
            expect(control).to_be_checked()
        else:
            expect(control).not_to_be_checked()

    def radio(self, scope, label):
        control = scope.get_by_role(
            "radio", name=label, exact=True
        )

        expect(control).to_have_count(1)

        return control

    def select_radio(self, scope, label):
        control = self.radio(scope, label)

        control.check()

        expect(control).to_be_checked()

    def date_input(self, scope, label, index=0):
        control = self.field_container(
            scope, label, index
        ).get_by_placeholder(
            "DD-MM-YYYY", exact=True
        )

        expect(control).to_have_count(1)

        return control

    def set_date(self, scope, label, value, index=0):
        control = self.date_input(
            scope, label, index
        )

        expect(control).to_be_editable()

        control.fill(value)
        control.press("Enter")
        control.press("Tab")

        expect(control).to_have_value(value)

    def clear_date(self, scope, label, index=0):
        date_input = self.date_input(scope, label, index)

        expect(date_input).to_be_visible()
        expect(date_input).to_be_enabled()

        # Return if the date field is already empty.
        if not date_input.input_value():
            return

        # Locate the corresponding date picker container.
        picker = date_input.locator(
            "xpath=ancestor::*["
            "contains(concat(' ', normalize-space(@class), ' '),"
            "' ant-picker ')][1]"
        )

        expect(picker).to_have_count(1)

        # Hover to reveal the clear icon.
        picker.hover()

        clear_icon = picker.locator(".ant-picker-clear")

        expect(clear_icon).to_be_visible()

        # Clear the selected date.
        clear_icon.click()

        # Verify the date has been cleared.
        expect(date_input).to_have_value("", timeout=5000)

    def button(self, scope, label):
        return scope.get_by_role(
            "button",
            name=re.compile(
                rf"{re.escape(label)}\s*$",
                re.IGNORECASE,
            ),
        )

    def assert_text_visible(self, scope, text):
        expect(
            scope.get_by_text(text, exact=True)
        ).to_be_visible()

    def assert_effective_date(self):
        expect(self.form_header).to_contain_text(
            "This form is effective from 1 May 2024"
        )

    def assert_government_logo(self):
        expect(self.government_logo).to_be_visible(
            timeout=15000
        )

        self.government_logo.evaluate(
            """async img => {
                await img.decode();
            }""",
            timeout=15000
        )

        assert self.government_logo.evaluate(
            """img => (
                img instanceof HTMLImageElement &&
                img.complete &&
                img.naturalWidth > 0
            )"""
        ), "Government logo image failed to load correctly."