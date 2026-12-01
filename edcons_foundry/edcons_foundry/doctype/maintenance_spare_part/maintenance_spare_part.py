import frappe
from frappe.model.document import Document

class MaintenanceSparePart(Document):
    def validate(self):
        if (self.minimum_qty or 0) < 0 or (self.current_qty or 0) < 0:
            frappe.throw("Minimum Stock Level and Available Stock Qty cannot be negative.")
        if self.current_qty is not None and self.minimum_qty is not None:
            if self.current_qty < self.minimum_qty:
                frappe.msgprint(
                    f"⚠️ Stock for <b>{self.item_name}</b> ({self.current_qty} {self.unit or ''}) "
                    f"is below minimum ({self.minimum_qty} {self.unit or ''}). Please reorder.",
                    title="Low Stock Alert", indicator="orange"
                )
