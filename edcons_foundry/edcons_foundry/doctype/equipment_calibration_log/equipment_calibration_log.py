import frappe
from frappe.model.document import Document
from frappe.utils import add_years, date_diff, today

class EquipmentCalibrationLog(Document):
    def validate(self):
        if self.calibration_date and not self.next_due_date:
            self.next_due_date = add_years(self.calibration_date, 1)
        if self.calibration_date and self.next_due_date and str(self.next_due_date) < str(self.calibration_date):
            frappe.throw("Next Due Date cannot be earlier than Calibration Date.")
        if self.next_due_date:
            days = date_diff(self.next_due_date, today())
            if days < 0:
                frappe.msgprint(f"⚠️ Calibration for <b>{self.equipment_name}</b> is OVERDUE!", indicator="red")
            elif days <= 15:
                frappe.msgprint(f"Calibration for <b>{self.equipment_name}</b> is due in {days} days.", indicator="orange")
