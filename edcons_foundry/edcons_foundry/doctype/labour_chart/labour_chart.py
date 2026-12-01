from frappe.model.document import Document

class LabourChart(Document):
    def validate(self):
        self.total_workers = len(self.workers or [])
