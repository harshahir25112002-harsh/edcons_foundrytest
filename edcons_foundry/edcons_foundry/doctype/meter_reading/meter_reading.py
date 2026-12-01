import frappe
from frappe.model.document import Document

class MeterReading(Document):
    def validate(self):
        if (self.kwh_reading or 0) < 0:
            frappe.throw("Current Meter Reading (kWh) cannot be negative.")
        if self.no_of_heats and self.no_of_heats < 0:
            frappe.throw("No. of Heats cannot be negative.")
        self.fetch_previous_reading()
        if self.previous_reading and (self.kwh_reading or 0) < self.previous_reading:
            frappe.throw(
                f"Current Meter Reading ({self.kwh_reading}) cannot be less than Previous Meter Reading ({self.previous_reading})."
            )
        if self.meter_type == "Furnace VCB" and not self.no_of_heats and self.date:
            self.no_of_heats = frappe.db.count("Furnace Heat", {"posting_date": self.date, "docstatus": ["<", 2]})
        self.calculate_consumed()

    def fetch_previous_reading(self):
        prev = frappe.db.get_value(
            "Meter Reading",
            {"meter_type": self.meter_type, "date": ("<", self.date), "name": ("!=", self.name or "")},
            "kwh_reading",
            order_by="date desc, creation desc"
        )
        self.previous_reading = prev or 0

    def calculate_consumed(self):
        consumed = (self.kwh_reading or 0) - (self.previous_reading or 0)
        self.kwh_consumed = round(consumed, 2) if consumed >= 0 else 0
        if self.meter_type == "Furnace VCB" and self.no_of_heats and self.no_of_heats > 0:
            self.avg_kwh_per_tonne = round(self.kwh_consumed / self.no_of_heats, 2)
        else:
            self.avg_kwh_per_tonne = 0
