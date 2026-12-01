from playwright.sync_api import expect

from pages.forms.formsCommonPage import FormsCommonPage


class FormsAppointmentPage(FormsCommonPage):

    SINGLE_APPOINTMENT = (
        "Single appointment for particular service(s)"
    )

    CONTINUING_APPOINTMENT = (
        "Continuing appointment"
    )

    @property
    def appointment_section(self):
        return self.part(4)

    @property
    def performance_section(self):
        return self.section_box(4, 1)

    @property
    def term_section(self):
        return self.section_box(4, 2)

    @property
    def price_section(self):
        return self.section_box(4, 3)

    @property
    def instructions_section(self):
        return self.section_box(4, 4)

    @property
    def termination_section(self):
        return self.part(5)

    @property
    def price_type_select(self):
        return self.dropdown(
            self.price_section,
            "Price type",
        )

    def available_services(self):
        return self.performance_section.get_by_role(
            "checkbox"
        )

    def set_service(self, service, enabled=True):
        self.set_checkbox(
            self.performance_section,
            service,
            enabled,
        )

    def select_services(self, services):
        for service in services:
            self.set_service(service)

    def clear_services(self):
        for checkbox in self.available_services().all():
            checkbox.uncheck()

            expect(checkbox).not_to_be_checked()

    def select_single_appointment(self):
        self.select_radio(
            self.term_section,
            self.SINGLE_APPOINTMENT,
        )

        expect(
            self.radio(
                self.term_section,
                self.CONTINUING_APPOINTMENT,
            )
        ).not_to_be_checked()

    def select_continuing_appointment(self):
        self.select_radio(
            self.term_section,
            self.CONTINUING_APPOINTMENT,
        )

        expect(
            self.radio(
                self.term_section,
                self.SINGLE_APPOINTMENT,
            )
        ).not_to_be_checked()

    def set_start_date(self, value):
        self.set_date(
            self.term_section,
            "Start date",
            value,
        )

    def set_end_date(self, value):
        self.set_date(
            self.term_section,
            "End date",
            value,
        )

    def price_type_options(self):
        return self.dropdown_values(
            self.price_type_select
        )

    def choose_price_type(self, value):
        self.select_dropdown(
            self.price_type_select,
            value,
        )

    def fill_price(self, value):
        self.fill_field(
            self.price_section,
            "Price",
            value,
        )

    def fill_electronic_price_from(self, value):
        self.fill_field(
            self.price_section,
            "Electronic listing search price from",
            value,
        )

    def fill_electronic_price_to(self, value):
        self.fill_field(
            self.price_section,
            "Electronic listing search price to",
            value,
        )

    def fill_price_range(self, minimum, maximum):
        self.fill_electronic_price_from(minimum)
        self.fill_electronic_price_to(maximum)

    def fill_instructions(self, value):
        self.fill_field(
            self.instructions_section,
            "Instructions / conditions",
            value,
        )

    def clear_instructions(self):
        self.clear_field(
            self.instructions_section,
            "Instructions / conditions",
        )

    def assert_appointment_sections(self):
        for section in (
            self.performance_section,
            self.term_section,
            self.price_section,
            self.instructions_section,
        ):
            expect(section).to_be_visible()

    def assert_termination_visible(self):
        expect(
            self.termination_section
        ).to_be_visible()

    def fill_appointment_details(self, data):
        if "services" in data:
            self.select_services(
                data["services"]
            )

        if data.get("term") == "single":
            self.select_single_appointment()

        elif data.get("term") == "continuing":
            self.select_continuing_appointment()

        if "start_date" in data:
            self.set_start_date(
                data["start_date"]
            )

        if "end_date" in data:
            self.set_end_date(
                data["end_date"]
            )

        if "price_type" in data:
            self.choose_price_type(
                data["price_type"]
            )

        if "price" in data:
            self.fill_price(data["price"])

        if "price_from" in data:
            self.fill_electronic_price_from(
                data["price_from"]
            )

        if "price_to" in data:
            self.fill_electronic_price_to(
                data["price_to"]
            )

        if "instructions" in data:
            self.fill_instructions(
                data["instructions"]
            )