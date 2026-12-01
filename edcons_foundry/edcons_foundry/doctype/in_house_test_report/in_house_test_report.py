from frappe.model.document import Document

class InHouseTestReport(Document):
    def validate(self):
        # Auto-set overall result based on parameter results
        results = [row.result for row in (self.parameters or [])]
        if results:
            self.overall_result = "Fail" if "Not OK" in results else "Pass"
