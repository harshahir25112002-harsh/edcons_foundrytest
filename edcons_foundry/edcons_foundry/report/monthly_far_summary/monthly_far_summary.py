import frappe
from frappe import _

def execute(filters=None):
    filters = filters or {}
    month = int(filters.get("month") or frappe.utils.nowdate()[5:7])
    year  = int(filters.get("year")  or frappe.utils.nowdate()[:4])

    columns = [
        {"label": _("Date"),          "fieldname": "date",          "fieldtype": "Date",    "width": 100},
        {"label": _("No. of Heats"),  "fieldname": "heats",         "fieldtype": "Int",     "width": 90},
        {"label": _("Total Charge (kg)"), "fieldname": "charge_kg", "fieldtype": "Float",   "width": 120},
        {"label": _("Liquid Metal (kg)"), "fieldname": "liquid_kg", "fieldtype": "Float",   "width": 120},
        {"label": _("Good Casting (kg)"), "fieldname": "good_kg",   "fieldtype": "Float",   "width": 130},
        {"label": _("Rejected (kg)"), "fieldname": "rejected_kg",   "fieldtype": "Float",   "width": 110},
        {"label": _("Yield %"),       "fieldname": "yield_pct",     "fieldtype": "Percent", "width": 90},
        {"label": _("kWh Consumed"),  "fieldname": "kwh",           "fieldtype": "Float",   "width": 110},
        {"label": _("kWh / Tonne"),   "fieldname": "kwh_per_tonne", "fieldtype": "Float",   "width": 110},
        {"label": _("Remarks"),       "fieldname": "remarks",       "fieldtype": "Data",    "width": 150},
    ]

    heats = frappe.db.sql("""
        SELECT
            posting_date,
            COUNT(name)          AS heats,
            SUM(total_charge_kg) AS charge_kg,
            SUM(liquid_metal_kg) AS liquid_kg,
            SUM(good_kg)         AS good_kg,
            SUM(rejected_kg)     AS rejected_kg,
            AVG(yield_pct)       AS yield_pct,
            SUM(kwh_consumed)    AS kwh,
            AVG(kwh_per_tonne)   AS kwh_per_tonne
        FROM `tabFurnace Heat`
        WHERE MONTH(posting_date) = %(month)s
          AND YEAR(posting_date)  = %(year)s
          AND docstatus = 1
        GROUP BY posting_date
        ORDER BY posting_date
    """, {"month": month, "year": year}, as_dict=1)

    data = []
    tot_heats, tot_charge, tot_liquid, tot_good, tot_rej, tot_kwh = 0, 0, 0, 0, 0, 0
    for h in heats:
        row = {
            "date":          h.posting_date,
            "heats":         h.heats or 0,
            "charge_kg":     round(h.charge_kg or 0, 2),
            "liquid_kg":     round(h.liquid_kg or 0, 2),
            "good_kg":       round(h.good_kg or 0, 2),
            "rejected_kg":   round(h.rejected_kg or 0, 2),
            "yield_pct":     round(h.yield_pct or 0, 2),
            "kwh":           round(h.kwh or 0, 2),
            "kwh_per_tonne": round(h.kwh_per_tonne or 0, 2),
        }
        tot_heats   += row["heats"]
        tot_charge  += row["charge_kg"]
        tot_liquid  += row["liquid_kg"]
        tot_good    += row["good_kg"]
        tot_rej     += row["rejected_kg"]
        tot_kwh     += row["kwh"]
        data.append(row)

    # Summary row
    total_yield = round(tot_good / tot_liquid * 100, 2) if tot_liquid else 0
    total_kwh_t = round(tot_kwh / (tot_liquid / 1000), 2) if tot_liquid else 0
    data.append({
        "date":          f"TOTAL — {month}/{year}",
        "heats":         tot_heats,
        "charge_kg":     round(tot_charge, 2),
        "liquid_kg":     round(tot_liquid, 2),
        "good_kg":       round(tot_good, 2),
        "rejected_kg":   round(tot_rej, 2),
        "yield_pct":     total_yield,
        "kwh":           round(tot_kwh, 2),
        "kwh_per_tonne": total_kwh_t,
        "remarks":       "MONTHLY TOTAL",
    })

    return columns, data
