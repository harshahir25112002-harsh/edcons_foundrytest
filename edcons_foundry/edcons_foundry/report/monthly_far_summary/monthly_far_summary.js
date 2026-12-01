frappe.query_reports["Monthly FAR Summary"] = {
    filters: [
        {
            fieldname: "month",
            label: __("Month"),
            fieldtype: "Select",
            options: "1\n2\n3\n4\n5\n6\n7\n8\n9\n10\n11\n12",
            default: String(frappe.datetime.nowdate().split("-")[1]).replace(/^0/, ""),
            reqd: 1
        },
        {
            fieldname: "year",
            label: __("Year"),
            fieldtype: "Int",
            default: frappe.datetime.nowdate().split("-")[0],
            reqd: 1
        }
    ]
};
