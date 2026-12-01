frappe.ui.form.on("Labour Chart", {
    refresh(frm) {
        if (frm.is_new() && !(frm.doc.workers || []).length) {
            frm.add_custom_button(__("Copy Yesterday's Workers"), async function() {
                const r = await frappe.call({
                    method: "frappe.client.get_list",
                    args: {
                        doctype: "Labour Chart",
                        filters: [["date", "<", frm.doc.date || frappe.datetime.get_today()]],
                        fields: ["name"],
                        order_by: "date desc, creation desc",
                        limit: 1
                    }
                });
                if (!r.message || !r.message.length) {
                    frappe.msgprint(__("No previous Labour Chart found."));
                    return;
                }
                const prev = await frappe.db.get_doc("Labour Chart", r.message[0].name);
                (prev.workers || []).forEach(w => {
                    const row = frm.add_child("workers");
                    Object.keys(w).forEach(k => {
                        if (!["name","owner","creation","modified","modified_by","parent","parentfield","parenttype","idx","doctype"].includes(k)) {
                            row[k] = w[k];
                        }
                    });
                });
                frm.refresh_field("workers");
                frappe.show_alert({message: __("Copied {0} workers", [(prev.workers || []).length]), indicator: "green"});
            }, __("Actions"));
        }
    }
});
