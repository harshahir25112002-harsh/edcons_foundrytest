"""1-click Demo Data Seeder for Edcons Foundry.

Run from UI (Foundry Settings -> Load Demo Data, or Shop Floor -> Menu -> Load Demo Data)
or via bench:
    bench --site <site> execute edcons_foundry.demo.load_demo_data
"""
import frappe
from frappe import _
from frappe.utils import add_days, today


def _get_default_hsn():
	if not frappe.db.exists("DocType", "GST HSN Code"):
		return "73251000"
	# Prefer a cast iron / foundry HSN if present, otherwise any existing 6/8-digit HSN
	hsn = (
		frappe.db.get_value("GST HSN Code", {"name": ["like", "7325%"]}, "name")
		or frappe.db.get_value("GST HSN Code", {"name": ["like", "72%"]}, "name")
		or frappe.db.get_value("GST HSN Code", {}, "name")
	)
	if not hsn:
		try:
			frappe.get_doc({"doctype": "GST HSN Code", "hsn_code": "73251000", "description": "Cast articles of iron or steel"}).insert(ignore_permissions=True)
			hsn = "73251000"
		except Exception:
			hsn = "732510"
	return hsn


def _ensure_item(item_code, item_name, item_group="All Item Groups", stock_uom="Nos", is_stock=1, extra=None):
	if frappe.db.exists("Item", item_code):
		return item_code
	fields = {
		"doctype": "Item",
		"item_code": item_code,
		"item_name": item_name,
		"item_group": item_group if frappe.db.exists("Item Group", item_group) else "All Item Groups",
		"stock_uom": stock_uom if frappe.db.exists("UOM", stock_uom) else "Nos",
		"is_stock_item": is_stock,
		**(extra or {}),
	}
	if frappe.get_meta("Item").has_field("gst_hsn_code") and not fields.get("gst_hsn_code"):
		fields["gst_hsn_code"] = _get_default_hsn()
	doc = frappe.get_doc(fields)
	doc.flags.ignore_mandatory = True
	doc.insert(ignore_permissions=True)
	return item_code


def _ensure_customer(name):
	if frappe.db.exists("Customer", name):
		return name
	cg = frappe.db.get_value("Customer Group", {}, "name") or "All Customer Groups"
	ter = frappe.db.get_value("Territory", {}, "name") or "All Territories"
	doc = frappe.get_doc({
		"doctype": "Customer",
		"customer_name": name,
		"customer_type": "Company",
		"customer_group": cg,
		"territory": ter,
	})
	doc.flags.ignore_mandatory = True
	doc.insert(ignore_permissions=True)
	return doc.name


def _ensure_supplier(name):
	if frappe.db.exists("Supplier", name):
		return name
	sg = frappe.db.get_value("Supplier Group", {}, "name") or "All Supplier Groups"
	doc = frappe.get_doc({
		"doctype": "Supplier",
		"supplier_name": name,
		"supplier_group": sg,
	})
	doc.flags.ignore_mandatory = True
	doc.insert(ignore_permissions=True)
	return doc.name


@frappe.whitelist()
def load_demo_data():
	frappe.only_for(("System Manager", "Foundry Supervisor", "Plant Head"))
	d = today()
	yesterday = add_days(d, -1)

	# 1. Masters: Customer, Supplier, Items, Furnace, Pattern
	customer = _ensure_customer("KISWOK Industries Pvt Ltd")
	supplier = _ensure_supplier("Tata Metaliks Ltd")

	pig_iron = _ensure_item("RM-PIG-IRON", "Pig Iron (Foundry Grade)", stock_uom="Kg")
	ms_scrap = _ensure_item("RM-MS-SCRAP", "MS Scrap", stock_uom="Kg")
	di_return = _ensure_item("RM-DI-RETURN", "DI Return Metal", stock_uom="Kg")
	fe_si = _ensure_item("RM-FE-SI", "Ferro Silicon 75%", stock_uom="Kg")

	fg_cover = _ensure_item("FG-DI-MH-500", "DI Manhole Cover 500x500 (D400)", stock_uom="Nos", extra={
		"casting_grade": "500/7",
		"casting_book_weight": 42.5,
	})
	fg_frame = _ensure_item("FG-CI-FR-500", "CI Frame 500x500", stock_uom="Nos", extra={
		"casting_grade": "FG 260",
		"casting_book_weight": 28.0,
	})

	if not frappe.db.exists("Furnace", "IF-1 (1.5T)"):
		frappe.get_doc({
			"doctype": "Furnace",
			"furnace_name": "IF-1 (1.5T)",
			"melt_type": "DI",
			"capacity_kg": 1500,
			"current_lining_no": 12,
		}).insert(ignore_permissions=True)

	if not frappe.db.exists("Pattern", "PAT-MH-500"):
		frappe.get_doc({
			"doctype": "Pattern",
			"pattern_code": "PAT-MH-500",
			"pattern_details": "DI Manhole Cover 500x500 Pattern Set",
			"item_code": fg_cover,
			"customer": customer,
			"ownership": "Customer",
			"status": "Active",
			"pattern_material": "Aluminium",
			"receiving_date": add_days(d, -15),
			"receiving_qty": 2,
			"castings_required": 500,
		}).insert(ignore_permissions=True)

	# Skip creating duplicate transactions if a demo heat for today already exists
	if frappe.db.exists("Furnace Heat", {"posting_date": d, "furnace": "IF-1 (1.5T)", "docstatus": 1}):
		return {"status": "already_loaded", "message": _("Demo data for today is already loaded.")}

	# 2. Furnace Heat (Submitted)
	heat = frappe.get_doc({
		"doctype": "Furnace Heat",
		"posting_date": d,
		"shift": "Day",
		"furnace": "IF-1 (1.5T)",
		"melt_type": "DI",
		"grade": "500/7",
		"kwh_start": 12000,
		"kwh_end": 12880,
		"liquid_metal_kg": 1450,
		"tapping_temp": 1460,
		"pouring_temp": 1390,
		"c_pct": 3.55,
		"si_pct": 2.45,
		"mn_pct": 0.32,
		"p_pct": 0.035,
		"s_pct": 0.012,
		"mg_pct": 0.042,
		"chemistry_status": "Accepted",
		"charge": [
			{"item_code": pig_iron, "qty_kg": 600, "rate": 46},
			{"item_code": ms_scrap, "qty_kg": 500, "rate": 38},
			{"item_code": di_return, "qty_kg": 380, "rate": 35},
			{"item_code": fe_si, "qty_kg": 20, "rate": 115},
		],
	})
	heat.flags.ignore_mandatory = True
	heat.insert(ignore_permissions=True)
	heat.submit()

	# 3. Chemical Analysis Report (linked to Heat)
	frappe.get_doc({
		"doctype": "Chemical Analysis Report",
		"heat": heat.name,
		"date": d,
		"sample_no": "SP-01",
		"grade": "500/7",
		"c_pct": 3.55,
		"si_pct": 2.45,
		"mn_pct": 0.32,
		"s_pct": 0.012,
		"p_pct": 0.035,
		"mg_pct": 0.042,
		"microstructure": "Ferrite + Pearlite",
		"tensile_strength": 525,
		"hardness": 195,
		"result": "OK",
	}).insert(ignore_permissions=True)

	# 4. Sand Mix Log (1 OK batch, 1 out-of-spec batch)
	sand = frappe.get_doc({
		"doctype": "Sand Mix Log",
		"posting_date": d,
		"shift": "Day",
		"mould_type": "Machine",
		"batches": [
			{
				"batch_no": "B-01", "machine": "VME Mixer 1", "batch_time": "08:30:00",
				"bentonite_kg": 12, "coal_dust_kg": 5, "new_sand_kg": 50, "used_sand_kg": 450,
				"moisture_pct": 3.2, "compactability_pct": 42, "gcs": 1250, "permeability": 175, "mould_hardness": 84,
			},
			{
				"batch_no": "B-02", "machine": "VME Mixer 1", "batch_time": "10:00:00",
				"bentonite_kg": 10, "coal_dust_kg": 4, "new_sand_kg": 40, "used_sand_kg": 460,
				"moisture_pct": 4.2, "compactability_pct": 52, "gcs": 880, "permeability": 165, "mould_hardness": 76,
			},
		],
	})
	sand.insert(ignore_permissions=True)
	sand.submit()

	# 5. Production Entry (Submitted)
	pe = frappe.get_doc({
		"doctype": "Production Entry",
		"posting_date": d,
		"shift": "Day",
		"melt_type": "DI",
		"items": [
			{
				"heat": heat.name, "moulding_type": "Machine", "customer": customer,
				"item_code": fg_cover, "grade": "500/7", "book_weight": 42.5,
				"pattern": "PAT-MH-500", "nos": 30, "rejected_nos": 2,
			},
		],
	})
	pe.flags.ignore_mandatory = True
	pe.insert(ignore_permissions=True)
	pe.submit()

	# 6. Shot Blast -> Finishing -> Visual Inspection -> Load Test -> Rejection Report
	sb = frappe.get_doc({
		"doctype": "Shot Blast Log",
		"posting_date": d,
		"shift": "Day",
		"items": [{"item_code": fg_cover, "heat": heat.name, "nos": 28, "rejected_nos": 1}],
	})
	sb.insert(ignore_permissions=True)
	sb.submit()

	fin = frappe.get_doc({
		"doctype": "Finishing Log",
		"posting_date": d,
		"shift": "Day",
		"items": [{
			"finishing_process": "Grinding", "item_code": fg_cover, "heat": heat.name,
			"received_nos": 27, "finished_nos": 26, "rejected_nos": 1, "actual_weight": 42.3,
		}],
	})
	fin.insert(ignore_permissions=True)
	fin.submit()

	vi = frappe.get_doc({
		"doctype": "Visual Inspection",
		"posting_date": d,
		"customer": customer,
		"items": [{"item_code": fg_cover, "heat": heat.name, "qty_checked": 26, "ok_qty": 26, "total_rejected": 0}],
	})
	vi.insert(ignore_permissions=True)
	vi.submit()

	lt = frappe.get_doc({
		"doctype": "Load Test Report",
		"posting_date": d,
		"customer": customer,
		"items": [{
			"item_code": fg_cover, "heat": heat.name,
			"standard": "EN 124 D400", "required_load_kn": 400, "applied_load_kn": 410, "result": "Pass",
		}],
	})
	lt.insert(ignore_permissions=True)
	lt.submit()

	if frappe.db.exists("Rejection Reason", "Blow Hole"):
		rr = frappe.get_doc({
			"doctype": "Rejection Report",
			"posting_date": d,
			"stage": "Pouring",
			"items": [{"item_code": fg_cover, "heat": heat.name, "reason": "Blow Hole", "qty_nos": 2, "weight_kg": 85}],
		})
		rr.insert(ignore_permissions=True)
		rr.submit()

	# 7. Maintenance, Energy & Checklists
	frappe.get_doc({
		"doctype": "Machine Breakdown Log",
		"date": d, "shift": "Day", "time_of_breakdown": "09:15:00",
		"equipment": "Shot Blasting Machine 1",
		"breakdown_details": "Impeller blade vibration and belt slip",
		"reason": "Worn V-belt", "status": "Open",
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Machine Breakdown Log",
		"date": yesterday, "shift": "Night", "time_of_breakdown": "21:00:00",
		"time_of_completion": "22:30:00", "equipment": "VME Sand Mixer",
		"breakdown_details": "Discharge gate pneumatic valve stuck",
		"reason": "Air pressure drop", "repair_procedure": "Cleaned solenoid & restored air line",
		"repaired_by": "Ramesh (Maint)", "status": "Closed",
	}).insert(ignore_permissions=True)

	for m_type, y_val, t_val in [("Main VCB", 45200, 46850), ("Furnace VCB", 28100, 29020)]:
		frappe.get_doc({
			"doctype": "Meter Reading", "date": yesterday, "time": "08:00:00",
			"meter_type": m_type, "kwh_reading": y_val,
		}).insert(ignore_permissions=True)
		frappe.get_doc({
			"doctype": "Meter Reading", "date": d, "time": "08:00:00",
			"meter_type": m_type, "kwh_reading": t_val,
		}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Preventive Maintenance Schedule",
		"machine": "Induction Furnace IF-1",
		"year": int(d[:4]),
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Hand Moulding Checklist",
		"date": d, "approved_by": "Supervisor",
		"items": [{"pattern_name": "PAT-MH-500", "heat_no": heat.name, "grade": "500/7", "load_class": "D400"}],
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Moulding Machine Checklist",
		"date": d, "shift": "Day", "contractor": "A.K. Enterprises", "item_name": fg_cover,
		"shots": [
			{"sl_no": 1, "time": "08:10:00", "top_condition": "OK", "bottom_condition": "OK"},
			{"sl_no": 2, "time": "08:15:00", "top_condition": "OK", "bottom_condition": "OK"},
			{"sl_no": 3, "time": "08:20:00", "top_condition": "Rejected", "bottom_condition": "OK", "remarks": "Sand edge drop"},
		],
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Labour Chart",
		"date": d, "shift": "Day", "group_name": "DI Moulding Line A",
		"workers": [
			{"employee_name": "Suresh Kumar", "profile": "EMP-01", "mc_operator": 1},
			{"employee_name": "Mahesh Yadav", "profile": "EMP-02", "pouring": 1},
			{"employee_name": "Raju Das", "profile": "EMP-03", "sand_mixture": 1},
		],
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Maintenance Spare Part",
		"item_name": "Shot Blast Impeller Blade Set", "part_code": "SB-IMP-08",
		"area": "Shot Blasting", "minimum_qty": 4, "current_qty": 2, "unit": "Set", "critical": 1,
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Equipment Calibration Log",
		"equipment_name": "Optical Emission Spectrometer", "serial_no": "OES-2024-09",
		"calibration_date": add_days(d, -355), "calibrated_by": "NABL Lab", "certificate_no": "CAL-9921", "result": "Pass",
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "In House Test Report",
		"supplier": supplier, "item": pig_iron, "brand": "Tata",
		"date_of_receipt": yesterday, "date_of_testing": d, "prepared_by": "Lab Tech",
		"parameters": [
			{"parameter": "Carbon %", "required_value": "3.8 - 4.2", "found_value": "4.05", "result": "OK"},
			{"parameter": "Silicon %", "required_value": "1.5 - 2.2", "found_value": "1.85", "result": "OK"},
		],
	}).insert(ignore_permissions=True)

	frappe.db.commit()
	return {"status": "success", "heat": heat.name, "message": _("Demo data loaded successfully! Refresh Shop Floor.")}

