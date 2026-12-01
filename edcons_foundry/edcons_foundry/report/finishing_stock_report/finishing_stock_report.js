frappe.query_reports["Finishing Stock Report"] = {
    filters: [
        { fieldname: "from_date", label: __("From Date"), fieldtype: "Date", default: frappe.datetime.nowdate() },
        { fieldname: "to_date",   label: __("To Date"),   fieldtype: "Date", default: frappe.datetime.nowdate() }
    ]
};
