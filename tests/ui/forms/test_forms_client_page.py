import pytest
from playwright.sync_api import expect

from pages.forms.formsClientPage import FormsClientPage
from pages.forms.formsSignaturePage import FormsSignaturePage
from pages.forms.formsReappointmentPage import FormsReappointmentPage


@pytest.mark.ui
class TestFormsClient:

    @pytest.fixture(autouse=True)
    def setup_client(self, new_form):
        self.form = FormsClientPage(new_form.page)

    def test_positive_client_section_visible(self):
        expect(self.form.client_section).to_be_visible()

    def test_positive_first_client_visible(self):
        expect(self.form.client(1)).to_be_visible()

    def test_positive_default_client_count(self):
        assert self.form.client_count() == 1

    def test_positive_all_client_fields_visible(self):
        self.form.assert_client_fields()

    def test_positive_client_required_indicators(self):
        self.form.assert_required_client_fields()

    def test_positive_existing_client_switch_visible(self):
        expect(
            self.form.existing_client_switch()
        ).to_be_visible()

    def test_positive_existing_client_switch_default(self):
        expect(
            self.form.existing_client_switch()
        ).to_have_attribute("aria-checked", "false")

    def test_positive_enable_existing_client(self):
        self.form.set_existing_client(True)

    def test_positive_disable_existing_client(self):
        self.form.set_existing_client(True)
        self.form.set_existing_client(False)

    def test_positive_default_client_type(self):
        assert self.form.selected_client_type() == "Individual"

    def test_positive_client_type_options(self):
        options = self.form.client_type_options()

        assert "Individual" in options
        assert len(options) == len(set(options))

    def test_positive_select_all_client_types(self):
        options = self.form.client_type_options()

        for option in options:
            self.form.choose_client_type(option)

            assert self.form.selected_client_type() == option

    @pytest.mark.parametrize(
        "name",
        [
            "QA Automation Client",
            "John Michael Smith",
            "Anne-Marie Smith",
            "Patrick O'Connor",
            "José García",
        ],
    )
    def test_positive_client_name_values(self, name):
        self.form.fill_client_name(name)

    @pytest.mark.parametrize("registered", [True, False])
    def test_positive_gst_selection(self, registered):
        self.form.set_gst(registered)

    def test_positive_gst_switching(self):
        self.form.set_gst(True)
        self.form.set_gst(False)
        self.form.set_gst(True)

    @pytest.mark.parametrize(
        "label,value",
        [
            ("Address", "25 QA Test Street"),
            ("Address", "Unit 5\n25 QA Test Street"),
            ("Suburb", "Brisbane"),
            ("Phone", "0730001234"),
            ("Fax", "0730005678"),
            ("Mobile", "0400123456"),
            ("Email address", "qa.forms@example.invalid"),
        ],
    )
    def test_positive_client_text_fields(self, label, value):
        self.form.fill_field(
            self.form.client(),
            label,
            value,
        )

    def test_positive_state_character_count(self):
        self.form.assert_segmented_count(
            self.form.client(), "State", 3
        )

    def test_positive_postcode_character_count(self):
        self.form.assert_segmented_count(
            self.form.client(), "Postcode", 4
        )

    def test_positive_client_state(self):
        self.form.fill_state("QLD")

    def test_positive_client_postcode(self):
        self.form.fill_postcode("4000")

    def test_positive_complete_client_details(self):
        data = {
            "client_type": "Individual",
            "name": "QA Automation Client",
            "gst": True,
            "address": "25 QA Test Street",
            "suburb": "Brisbane",
            "state": "QLD",
            "postcode": "4000",
            "phone": "0730001234",
            "fax": "0730005678",
            "mobile": "0400123456",
            "email": "qa.forms@example.invalid",
        }

        self.form.fill_client_details(data)
        self.form.assert_client_details(data)

    def test_positive_add_client_button(self):
        expect(self.form.add_client_button).to_be_visible()
        expect(self.form.add_client_button).to_be_enabled()

    def test_positive_add_second_client(self):
        self.form.add_client()

        assert self.form.client_count() == 2

    def test_positive_add_third_client(self):
        self.form.add_clients(2)

        assert self.form.client_count() == 3

    def test_positive_client_numbering(self):
        self.form.add_clients(2)
        self.form.assert_client_numbering()

    def test_positive_new_client_fields_empty(self):
        self.form.add_client()
        self.form.assert_client_empty(2)

    def test_positive_multiple_client_details(self):
        self.form.add_client()

        self.form.fill_client_name(
            "QA Automation First Client", 1
        )

        self.form.fill_client_name(
            "QA Automation Second Client", 2
        )

        self.form.fill_client_email(
            "qa.first@example.invalid", 1
        )

        self.form.fill_client_email(
            "qa.second@example.invalid", 2
        )

        self.form.assert_client_details(
            {
                "name": "QA Automation First Client",
                "email": "qa.first@example.invalid",
            },
            1,
        )

        self.form.assert_client_details(
            {
                "name": "QA Automation Second Client",
                "email": "qa.second@example.invalid",
            },
            2,
        )

    def test_positive_multiple_client_signature_sections(self):
        self.form.add_client()

        signatures = FormsSignaturePage(self.form.page)
        signatures.assert_client_signature_count(2)

    def test_positive_multiple_client_reappointment_sections(self):
        self.form.add_client()

        reappointment = FormsReappointmentPage(self.form.page)
        reappointment.assert_reappointment_client_count(2)

    def test_negative_add_client_overwrites_first_client(self):
        self.form.fill_client_name("QA Original Client")

        self.form.add_client()
        self.form.fill_client_name("QA Additional Client", 2)

        self.form.assert_client_details(
            {"name": "QA Original Client"},
            1,
        )

    def test_negative_alphabetic_postcode(self):
        inputs = self.form.segmented_inputs(
            self.form.client(),
            "Postcode",
        )

        inputs.first.fill("A")

        assert not any(
            character.isalpha()
            for character in self.form.segmented_value(
                self.form.client(), "Postcode"
            )
        )

    def test_negative_postcode_exceeds_length(self):
        inputs = self.form.segmented_inputs(
            self.form.client(),
            "Postcode",
        )

        inputs.first.press_sequentially("123456789")

        assert len(
            self.form.segmented_value(
                self.form.client(), "Postcode"
            )
        ) <= 4

    def test_negative_state_exceeds_length(self):
        inputs = self.form.segmented_inputs(
            self.form.client(),
            "State",
        )

        inputs.first.press_sequentially("QLDABCDEF")

        assert len(
            self.form.segmented_value(
                self.form.client(), "State"
            )
        ) <= 3

    @pytest.mark.parametrize(
        "email",
        [
            "invalidemail",
            "invalid@",
            "@example.com",
            "invalid email@example.com",
        ],
    )
    def test_negative_invalid_email_format(self, email):
        control = self.form.field(
            self.form.client(),
            "Email address",
        )

        control.fill(email)

        assert control.evaluate(
            "element => element.validity.typeMismatch"
        ), f"Invalid email accepted: {email}"