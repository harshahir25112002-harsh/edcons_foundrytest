import frappe
from frappe.model.document import Document

DEFAULT_PM_TASKS = [
    ("Check oil level & hydraulic leaks", "Weekly"),
    ("Clean air filters & cooling fans", "Weekly"),
    ("Grease bearings, pins & moving joints", "Bi-Weekly"),
    ("Inspect belts, chains & couplings", "Monthly"),
    ("Check electrical connections & earthing", "Monthly"),
    ("Calibrate sensors / pressure gauges", "Half Yearly"),
    ("Full overhaul & alignment check", "Yearly"),
]

class PreventiveMaintenanceSchedule(Document):
    def validate(self):
        if self.year and (self.year < 2020 or self.year > 2100):
            frappe.throw("Please enter a valid 4-digit Year (e.g. 2026).")
        if not self.pm_items:
            for idx, (task, freq) in enumerate(DEFAULT_PM_TASKS, start=1):
                self.append("pm_items", {
                    "sl_no": idx,
                    "item_to_attend": task,
                    "frequency": freq,
                })
