import frappe
from frappe import _

def execute(filters=None):
    filters = filters or {}
    from_date = filters.get("from_date") or frappe.utils.today()
    to_date   = filters.get("to_date")   or frappe.utils.today()

    columns = [
        {"label": _("Item"),              "fieldname": "item_code",     "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": _("Description"),       "fieldname": "item_name",     "fieldtype": "Data", "width": 180},
        {"label": _("Received UF (Nos)"), "fieldname": "received_uf",   "fieldtype": "Int",  "width": 130},
        {"label": _("Finishing Rej"),     "fieldname": "fin_rej",       "fieldtype": "Int",  "width": 110},
        {"label": _("Net Good (Nos)"),    "fieldname": "net_good",      "fieldtype": "Int",  "width": 110},
        {"label": _("Finished Done"),     "fieldname": "fin_done",      "fieldtype": "Int",  "width": 110},
        {"label": _("Unfinished Stock"),  "fieldname": "uf_stock",      "fieldtype": "Int",  "width": 120},
        {"label": _("Dispatch"),          "fieldname": "dispatch",      "fieldtype": "Float","width": 100},
        {"label": _("Stock In Hand"),     "fieldname": "stock_in_hand", "fieldtype": "Float","width": 120},
    ]

    fin = frappe.db.sql("""
        SELECT
            fli.item_code,
            fli.item_name,
            SUM(fli.received_nos) AS received_uf,
            SUM(fli.rejected_nos) AS fin_rej,
            SUM(fli.finished_nos) AS fin_done
        FROM `tabFinishing Log Item` fli
        JOIN `tabFinishing Log` fl ON fl.name = fli.parent
        WHERE fl.docstatus = 1
          AND fl.posting_date BETWEEN %(from_date)s AND %(to_date)s
        GROUP BY fli.item_code, fli.item_name
        ORDER BY fli.item_code
    """, {"from_date": from_date, "to_date": to_date}, as_dict=1)

    data = []
    for row in fin:
        recv = row.received_uf or 0
        rej  = row.fin_rej or 0
        done = row.fin_done or 0
        net_good = recv - rej
        uf_stock  = recv - done - rej
        data.append({
            "item_code":    row.item_code,
            "item_name":    row.item_name,
            "received_uf":  recv,
            "fin_rej":      rej,
            "net_good":     net_good,
            "fin_done":     done,
            "uf_stock":     max(uf_stock, 0),
            "dispatch":     0,  # To be filled from Delivery Notes if DN linked
            "stock_in_hand": max(done, 0),
        })
    return columns, data
