from frappe.model.document import Document

class MouldingMachineChecklist(Document):
    def validate(self):
        rows = self.shots or []
        self.total_shots    = len(rows)
        self.total_rejected = sum(1 for r in rows if r.top_condition == "Rejected" or r.bottom_condition == "Rejected")
