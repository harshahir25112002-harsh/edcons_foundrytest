import frappe
from frappe.model.document import Document

class WeeklyMaintenanceLog(Document):
    def validate(self):
        if self.in_time and self.out_time and str(self.in_time) > str(self.out_time):
            frappe.throw("Out Time must be after In Time.")
        if self.workers:
            self.no_of_workers = len(self.workers)
