frappe.query_reports["Machine Breakdown Summary"] = {
    filters: [
        { fieldname: "from_date", label: __("From Date"), fieldtype: "Date", default: frappe.datetime.add_months(frappe.datetime.nowdate(), -1) },
        { fieldname: "to_date",   label: __("To Date"),   fieldtype: "Date", default: frappe.datetime.nowdate() }
    ]
};
