import frappe
from frappe import _

def execute(filters=None):
    filters = filters or {}
    from_date = filters.get("from_date") or frappe.utils.add_months(frappe.utils.today(), -1)
    to_date   = filters.get("to_date")   or frappe.utils.today()

    columns = [
        {"label": _("Equipment"),         "fieldname": "equipment",       "fieldtype": "Data",    "width": 180},
        {"label": _("No. of Breakdowns"), "fieldname": "breakdown_count", "fieldtype": "Int",     "width": 140},
        {"label": _("Total Downtime (h)"),"fieldname": "total_downtime",  "fieldtype": "Float",   "width": 150},
        {"label": _("Avg Downtime (h)"),  "fieldname": "avg_downtime",    "fieldtype": "Float",   "width": 140},
        {"label": _("Open Issues"),       "fieldname": "open_issues",     "fieldtype": "Int",     "width": 100},
    ]

    data_raw = frappe.db.sql("""
        SELECT
            equipment,
            COUNT(name) AS breakdown_count,
            SUM(downtime_hours) AS total_downtime,
            AVG(downtime_hours) AS avg_downtime,
            SUM(CASE WHEN status IN ('Open','In Progress') THEN 1 ELSE 0 END) AS open_issues
        FROM `tabMachine Breakdown Log`
        WHERE date BETWEEN %(from_date)s AND %(to_date)s
        GROUP BY equipment
        ORDER BY total_downtime DESC
    """, {"from_date": from_date, "to_date": to_date}, as_dict=1)

    data = []
    for row in data_raw:
        data.append({
            "equipment":       row.equipment,
            "breakdown_count": row.breakdown_count or 0,
            "total_downtime":  round(row.total_downtime or 0, 2),
            "avg_downtime":    round(row.avg_downtime or 0, 2),
            "open_issues":     row.open_issues or 0,
        })
    return columns, data
