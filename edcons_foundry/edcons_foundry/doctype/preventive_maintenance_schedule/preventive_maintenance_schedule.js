frappe.ui.form.on("Preventive Maintenance Schedule", {
    refresh(frm) {
        const months = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"];
        const cur = new Date().getMonth();
        frm.add_custom_button(__("Mark This Month Done"), function() {
            const m = months[cur];
            (frm.doc.pm_items || []).forEach((row, idx) => {
                frappe.model.set_value(row.doctype, row.name, m + "_done", 1);
                frappe.model.set_value(row.doctype, row.name, m + "_date", frappe.datetime.get_today());
            });
            frm.refresh_field("pm_items");
            frappe.show_alert({message: __("Marked current month as done"), indicator: "green"});
        }, __("Actions"));
    }
});
