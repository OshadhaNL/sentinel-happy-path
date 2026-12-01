import re

import pytest
from playwright.sync_api import expect

from pages.forms.form6Page import Form6Page


@pytest.mark.ui
class TestForm6:

    @pytest.fixture(autouse=True)
    def setup_form6(self, forms_page):
        self.form = Form6Page(forms_page.page)
        self.form.open_form()

    def test_positive_form6_selected(self):
        assert self.form.selected_form_type() == "Form 6"

    def test_positive_form6_header(self):
        self.form.assert_form6_loaded()

    def test_positive_form6_region_default(self):
        assert self.form.selected_dropdown_value(
            self.form.region_select
        ) == "Queensland"

    def test_positive_form6_region_options(self):
        options = self.form.dropdown_values(
            self.form.region_select
        )

        assert "Queensland" in options

    def test_positive_form6_tabs_visible(self):
        expect(self.form.form6_tab).to_be_visible()
        expect(self.form.form6a_tab).to_be_visible()

    def test_positive_switch_to_form6a(self):
        self.form.select_form_type("Form 6A")

        assert self.form.selected_form_type() == "Form 6A"

    def test_positive_switch_back_to_form6(self):
        self.form.select_form_type("Form 6A")
        self.form.select_form_type("Form 6")

        assert self.form.selected_form_type() == "Form 6"

    def test_positive_form6_government_logo(self):
        self.form.assert_government_logo()

    def test_positive_form6_effective_date(self):
        self.form.assert_effective_date()

    @pytest.mark.parametrize("part_number", range(1, 11))
    def test_positive_form6_part_visible(self, part_number):
        expect(
            self.form.part_heading(part_number)
        ).to_be_visible()

    def test_positive_form6_licensee_options(self):
        self.form.assert_licensee_types()

    def test_positive_form6_service_options(self):
        self.form.assert_service_types()

    def test_positive_form6_electronic_price_fields(self):
        self.form.assert_electronic_price_fields()

    def test_positive_form6_residential_repairs(self):
        self.form.assert_residential_repairs_fields()

    def test_positive_form6_termination_information(self):
        self.form.assert_termination_information()

    def test_negative_multiple_form_tabs_active(self):
        active_form_tabs = self.form.page.locator(
            "main .tab-z-option.active"
        ).filter(
            has_text=re.compile(r"^\s*Form\s+6A?\s*$")
        )

        expect(active_form_tabs).to_have_count(1)