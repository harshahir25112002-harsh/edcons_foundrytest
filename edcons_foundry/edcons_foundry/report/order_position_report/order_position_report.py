import frappe
from frappe import _

def execute(filters=None):
    filters = filters or {}
    from_date = filters.get("from_date") or frappe.utils.add_months(frappe.utils.today(), -1)
    to_date   = filters.get("to_date")   or frappe.utils.today()

    columns = [
        {"label": _("Item"),          "fieldname": "item_code",    "fieldtype": "Link",    "options": "Item",     "width": 150},
        {"label": _("Description"),   "fieldname": "item_name",    "fieldtype": "Data",    "width": 200},
        {"label": _("Order Qty"),     "fieldname": "order_qty",    "fieldtype": "Float",   "width": 100},
        {"label": _("Cast (Nos)"),    "fieldname": "cast_nos",     "fieldtype": "Int",     "width": 100},
        {"label": _("Cast (kg)"),     "fieldname": "cast_kg",      "fieldtype": "Float",   "width": 100},
        {"label": _("Rejected (kg)"), "fieldname": "rejected_kg",  "fieldtype": "Float",   "width": 110},
        {"label": _("Good (kg)"),     "fieldname": "good_kg",      "fieldtype": "Float",   "width": 100},
        {"label": _("Balance (kg)"),  "fieldname": "balance_kg",   "fieldtype": "Float",   "width": 110},
        {"label": _("Rejection %"),   "fieldname": "rej_pct",      "fieldtype": "Percent", "width": 100},
    ]

    prod = frappe.db.sql("""
        SELECT
            pei.item_code,
            pei.item_name,
            SUM(pei.nos) AS cast_nos,
            SUM(pei.weight_kg) AS cast_kg,
            SUM(pei.rejected_nos * COALESCE(pei.book_weight, 0)) AS rejected_kg,
            SUM(pei.good_nos * COALESCE(pei.book_weight, 0)) AS good_kg
        FROM `tabProduction Entry Item` pei
        JOIN `tabProduction Entry` pe ON pe.name = pei.parent
        WHERE pe.docstatus = 1
          AND pe.posting_date BETWEEN %(from_date)s AND %(to_date)s
        GROUP BY pei.item_code, pei.item_name
        ORDER BY pei.item_code
    """, {"from_date": from_date, "to_date": to_date}, as_dict=1)

    # Pull open Sales Orders for balance
    so_map = {}
    so_items = frappe.db.sql("""
        SELECT soi.item_code, SUM(soi.qty - soi.delivered_qty) AS balance_qty
        FROM `tabSales Order Item` soi
        JOIN `tabSales Order` so ON so.name = soi.parent
        WHERE so.docstatus = 1 AND so.status NOT IN ('Completed', 'Cancelled')
        GROUP BY soi.item_code
    """, as_dict=1)
    for s in so_items:
        so_map[s.item_code] = s.balance_qty or 0

    data = []
    for row in prod:
        cast_kg  = row.cast_kg     or 0
        good_kg  = row.good_kg     or 0
        rej_kg   = row.rejected_kg or 0
        order_q  = so_map.get(row.item_code, 0)
        balance  = round(order_q - good_kg, 2)
        rej_pct  = round(rej_kg / cast_kg * 100, 2) if cast_kg else 0
        data.append({
            "item_code":   row.item_code,
            "item_name":   row.item_name,
            "order_qty":   round(order_q, 2),
            "cast_nos":    row.cast_nos or 0,
            "cast_kg":     round(cast_kg, 2),
            "rejected_kg": round(rej_kg, 2),
            "good_kg":     round(good_kg, 2),
            "balance_kg":  balance,
            "rej_pct":     rej_pct,
        })

    return columns, data
