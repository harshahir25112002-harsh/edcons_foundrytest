import frappe
from frappe.model.document import Document
from frappe.utils import nowtime

class MachineBreakdownLog(Document):
    def validate(self):
        if self.status == "Closed" and not self.time_of_completion:
            self.time_of_completion = nowtime()
        self.validate_times()
        self.calculate_downtime()

    def calculate_downtime(self):
        if self.time_of_breakdown and self.time_of_completion:
            try:
                start = frappe.utils.get_datetime(f"2000-01-01 {self.time_of_breakdown}")
                end   = frappe.utils.get_datetime(f"2000-01-01 {self.time_of_completion}")
                diff  = (end - start).total_seconds() / 3600
                self.downtime_hours = round(diff, 2) if diff >= 0 else 0
            except Exception:
                pass

    def validate_times(self):
        if (self.time_of_breakdown and self.time_of_completion
                and str(self.time_of_breakdown) > str(self.time_of_completion)):
            frappe.throw("Time of Completion must be after Time of Breakdown.")

    def on_update(self):
        if self.status == "Open" and self.downtime_hours and self.downtime_hours > 4:
            self.send_breakdown_alert()

    def send_breakdown_alert(self):
        managers = frappe.get_all("User", filters={"role_profile_name": "Maintenance Manager"}, pluck="name")
        for mgr in managers:
            frappe.sendmail(
                recipients=[mgr],
                subject=f"[ALERT] Machine Breakdown Open > 4 hrs: {self.equipment}",
                message=f"Breakdown on <b>{self.equipment}</b> (Date: {self.date}) has been open for more than 4 hours.<br>Details: {self.breakdown_details}<br>Please review: {frappe.utils.get_url()}/app/machine-breakdown-log/{self.name}"
            )
