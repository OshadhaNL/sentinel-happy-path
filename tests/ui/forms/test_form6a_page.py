import pytest
from playwright.sync_api import expect

from pages.forms.form6APage import Form6APage


@pytest.mark.ui
class TestForm6A:

    @pytest.fixture(autouse=True)
    def setup_form6a(self, forms_page):
        self.form = Form6APage(forms_page.page)
        self.form.open_form()

    def test_positive_form6a_selected(self):
        assert self.form.selected_form_type() == "Form 6A"

    def test_positive_form6a_header(self):
        self.form.assert_form6a_loaded()

    def test_positive_form6a_region_default(self):
        assert self.form.selected_dropdown_value(
            self.form.region_select
        ) == "Queensland"

    def test_positive_form6a_government_logo(self):
        self.form.assert_government_logo()

    def test_positive_form6a_effective_date(self):
        self.form.assert_effective_date()

    @pytest.mark.parametrize("part_number", range(1, 11))
    def test_positive_form6a_part_visible(self, part_number):
        expect(
            self.form.part_heading(part_number)
        ).to_be_visible()

    def test_positive_form6a_licensee_options(self):
        self.form.assert_licensee_types()

    @pytest.mark.parametrize(
        "service",
        [
            "Sale",
            "Purchase",
            "Letting / collection of rent / management",
            "Leasing",
            "Auction",
            "Other",
        ],
    )
    def test_positive_form6a_service_options(self, service):
        self.form.assert_service_available(service)

    def test_positive_form6a_commercial_repairs(self):
        self.form.assert_commercial_repairs_field(
            "Maximum value payable by the agent "
            "without prior client approval"
        )

    def test_negative_form6a_residential_price_fields(self):
        self.form.assert_residential_price_fields_absent()

    def test_negative_form6a_resident_letting_agent(self):
        expect(
            self.form.part(2).get_by_role(
                "checkbox",
                name="Resident letting agent",
                exact=True,
            )
        ).to_have_count(0)

    def test_positive_switch_form6a_to_form6(self):
        self.form.select_form_type("Form 6")

        assert self.form.selected_form_type() == "Form 6"