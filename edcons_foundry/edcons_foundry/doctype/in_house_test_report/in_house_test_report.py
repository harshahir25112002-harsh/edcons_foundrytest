import frappe
from frappe.model.document import Document

class InHouseTestReport(Document):
    def validate(self):
        if self.date_of_receipt and self.date_of_testing and str(self.date_of_testing) < str(self.date_of_receipt):
            frappe.throw("Date of Testing cannot be earlier than Date of Receipt.")
        results = [row.result for row in (self.parameters or [])]
        if results:
            self.overall_result = "Fail" if "Not OK" in results else "Pass"
