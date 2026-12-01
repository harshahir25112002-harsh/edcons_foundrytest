import frappe
from frappe.model.document import Document

class ChemicalAnalysisReport(Document):
    def validate(self):
        for f in ["c_pct","si_pct","mn_pct","s_pct","p_pct","mg_pct","cr_pct","cu_pct"]:
            val = self.get(f)
            if val is not None and (val < 0 or val > 100):
                frappe.throw(f"Element percentage ({f}) must be between 0 and 100.")
        self.calculate_ce()

    def calculate_ce(self):
        """Carbon Equivalent = C + (Si + P) / 4.3"""
        c  = self.c_pct  or 0
        si = self.si_pct or 0
        p  = self.p_pct  or 0
        self.ce_pct = round(c + (si + p) / 4.3, 3)

    def on_save(self):
        """Write spectro data and lab status back to the linked Furnace Heat."""
        if self.heat:
            update = {}
            for f in ["c_pct","si_pct","mn_pct","s_pct","p_pct","mg_pct","cr_pct","cu_pct","ce_pct"]:
                val = self.get(f)
                if val:
                    update[f] = val
            if self.result == "OK":
                update["chemistry_status"] = "Accepted"
            elif self.result == "Not OK":
                update["chemistry_status"] = "Rejected"
            if update:
                frappe.db.set_value("Furnace Heat", self.heat, update)
                frappe.db.commit()
