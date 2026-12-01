frappe.query_reports["First Line Inspection"] = {
    filters: [
        { fieldname: "from_date", label: __("From Date"), fieldtype: "Date", default: frappe.datetime.nowdate() },
        { fieldname: "to_date",   label: __("To Date"),   fieldtype: "Date", default: frappe.datetime.nowdate() },
        { fieldname: "item_code", label: __("Item"),      fieldtype: "Link", options: "Item" }
    ]
};
