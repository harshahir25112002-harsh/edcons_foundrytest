import frappe
from frappe.model.document import Document

class MaintenanceSparePart(Document):
    def validate(self):
        if self.current_qty is not None and self.minimum_qty is not None:
            if self.current_qty < self.minimum_qty:
                frappe.msgprint(
                    f"⚠️ Stock for <b>{self.item_name}</b> ({self.current_qty} {self.unit}) "
                    f"is below minimum ({self.minimum_qty} {self.unit}). Please reorder.",
                    title="Low Stock Alert", indicator="orange"
                )
