from datetime import date

import pytest
from playwright.sync_api import expect

from pages.forms.formsAgencyPage import FormsAgencyPage


@pytest.mark.ui
class TestFormsAgency:

    @pytest.fixture(autouse=True)
    def setup_agency(self, new_form):
        self.form = FormsAgencyPage(new_form.page)

    def acknowledgement_labels(self):
        if self.form.selected_form_type() == "Form 6A":
            return (
                "Client - full name",
                "Agent - full name",
            )

        return (
            "Client acknowledgement – full name",
            "Agent acknowledgement – full name",
        )

    def test_positive_agency_section_visible(self):
        expect(self.form.agency_section).to_be_visible()

    def test_positive_agency_options_visible(self):
        self.form.assert_agency_options()

    @pytest.mark.parametrize(
        "agency",
        ["Open listing", "Sole agency", "Exclusive agency"],
    )
    def test_positive_select_agency_type(self, agency):
        self.form.set_agency_type(agency)

        expect(
            self.form.agency_checkbox(agency)
        ).to_be_checked()

    def test_positive_change_agency_type(self):
        self.form.set_agency_type("Open listing")
        self.form.set_agency_type("Open listing", False)
        self.form.set_agency_type("Sole agency")

        expect(
            self.form.agency_checkbox("Sole agency")
        ).to_be_checked()

    def test_positive_deselect_agency_type(self):
        self.form.set_agency_type("Exclusive agency")
        self.form.set_agency_type("Exclusive agency", False)

    @pytest.mark.parametrize("agree", [True, False])
    def test_positive_open_listing_agreement(self, agree):
        self.form.set_agency_type("Sole agency")

        scope = self.form.agency_section

        selected = "agree" if agree else "do-not-agree"

        radio = scope.locator(
            f'input[type="radio"][value="{selected}"]'
        )

        radio.check()

        expect(radio).to_be_checked()

    def test_negative_agreement_options_both_selected(self):
        self.form.set_agency_type("Sole agency")

        scope = self.form.agency_section

        agree = scope.locator(
            'input[type="radio"][value="agree"]'
        )

        disagree = scope.locator(
            'input[type="radio"][value="do-not-agree"]'
        )

        agree.check()
        disagree.check()

        expect(disagree).to_be_checked()
        expect(agree).not_to_be_checked()

    def test_positive_client_acknowledgement_name(self):
        client_label, _ = self.acknowledgement_labels()

        self.form.fill_field(
            self.form.agency_section,
            client_label,
            "QA Automation Client",
        )

    def test_positive_agent_acknowledgement_name(self):
        _, agent_label = self.acknowledgement_labels()

        self.form.fill_field(
            self.form.agency_section,
            agent_label,
            "QA Automation Agent",
        )

    @pytest.mark.parametrize("index", [0, 1])
    def test_positive_acknowledgement_date(self, index):
        today = date.today().strftime("%d-%m-%Y")

        self.form.set_date(
            self.form.agency_section,
            "Date",
            today,
            index=index,
        )

    def test_negative_acknowledgement_names_overwritten(self):
        client_label, agent_label = self.acknowledgement_labels()

        scope = self.form.agency_section

        self.form.fill_field(
            scope,
            client_label,
            "QA Client Name",
        )

        self.form.fill_field(
            scope,
            agent_label,
            "QA Agent Name",
        )

        expect(
            self.form.field(scope, client_label)
        ).to_have_value("QA Client Name")

    @pytest.mark.parametrize("index", [0, 1])
    def test_negative_invalid_acknowledgement_date(self, index):
        control = self.form.date_input(
            self.form.agency_section,
            "Date",
            index=index,
        )

        control.fill("31-02-2027")
        control.press("Tab")

        expect(control).not_to_have_value("31-02-2027")