import frappe
from frappe import _

def execute(filters=None):
    filters = filters or {}
    from_date = filters.get("from_date") or frappe.utils.today()
    to_date   = filters.get("to_date")   or frappe.utils.today()
    item_code = filters.get("item_code")

    columns = [
        {"label": _("Item"),              "fieldname": "item_code",    "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": _("Description"),       "fieldname": "item_name",    "fieldtype": "Data", "width": 180},
        {"label": _("Day Cast (Nos)"),    "fieldname": "day_cast",     "fieldtype": "Int",  "width": 110},
        {"label": _("Night Cast (Nos)"),  "fieldname": "night_cast",   "fieldtype": "Int",  "width": 120},
        {"label": _("Total Cast"),        "fieldname": "total_cast",   "fieldtype": "Int",  "width": 100},
        {"label": _("Pouring Rej"),       "fieldname": "pour_rej",     "fieldtype": "Int",  "width": 100},
        {"label": _("ShotBlast Rej"),     "fieldname": "sb_rej",       "fieldtype": "Int",  "width": 110},
        {"label": _("Total Rejection"),   "fieldname": "total_rej",    "fieldtype": "Int",  "width": 110},
        {"label": _("Good Casting (kg)"), "fieldname": "good_kg",      "fieldtype": "Float","width": 130},
        {"label": _("Rejection %"),       "fieldname": "rej_pct",      "fieldtype": "Percent","width": 100},
    ]

    cond = "pe.docstatus = 1 AND pe.posting_date BETWEEN %(from_date)s AND %(to_date)s"
    if item_code:
        cond += " AND pei.item_code = %(item_code)s"

    data_raw = frappe.db.sql(f"""
        SELECT
            pei.item_code,
            pei.item_name,
            SUM(CASE WHEN pe.shift = 'Day'   THEN pei.nos ELSE 0 END) AS day_cast,
            SUM(CASE WHEN pe.shift = 'Night' THEN pei.nos ELSE 0 END) AS night_cast,
            SUM(pei.nos) AS total_cast,
            SUM(pei.rejected_nos) AS pour_rej,
            SUM(pei.good_nos * COALESCE(pei.book_weight, 0)) AS good_kg
        FROM `tabProduction Entry Item` pei
        JOIN `tabProduction Entry` pe ON pe.name = pei.parent
        WHERE {cond}
        GROUP BY pei.item_code, pei.item_name
        ORDER BY pei.item_code
    """, {"from_date": from_date, "to_date": to_date, "item_code": item_code}, as_dict=1)

    # Shot blast rejection by item
    sb_rej_map = {}
    sb_data = frappe.db.sql("""
        SELECT sbi.item_code, SUM(sbi.rejected_nos) AS sb_rej
        FROM `tabShot Blast Item` sbi
        JOIN `tabShot Blast Log` sb ON sb.name = sbi.parent
        WHERE sb.docstatus = 1
          AND sb.posting_date BETWEEN %(from_date)s AND %(to_date)s
        GROUP BY sbi.item_code
    """, {"from_date": from_date, "to_date": to_date}, as_dict=1)
    for s in sb_data:
        sb_rej_map[s.item_code] = s.sb_rej or 0

    data = []
    for row in data_raw:
        total_rej = (row.pour_rej or 0) + sb_rej_map.get(row.item_code, 0)
        total_cast = row.total_cast or 0
        rej_pct    = round(total_rej / total_cast * 100, 2) if total_cast else 0
        data.append({
            "item_code":  row.item_code,
            "item_name":  row.item_name,
            "day_cast":   row.day_cast   or 0,
            "night_cast": row.night_cast or 0,
            "total_cast": total_cast,
            "pour_rej":   row.pour_rej   or 0,
            "sb_rej":     sb_rej_map.get(row.item_code, 0),
            "total_rej":  total_rej,
            "good_kg":    round(row.good_kg or 0, 2),
            "rej_pct":    rej_pct,
        })
    return columns, data
