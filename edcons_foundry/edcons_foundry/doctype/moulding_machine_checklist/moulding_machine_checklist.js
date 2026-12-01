frappe.ui.form.on("Moulding Machine Checklist", {
    refresh(frm) {
        frm.add_custom_button(__("Add 10 OK Shots"), function() {
            const existing = (frm.doc.shots || []).length;
            const now = frappe.datetime.now_time();
            for (let i = 1; i <= 10; i++) {
                frm.add_child("shots", {
                    sl_no: existing + i,
                    time: now,
                    top_condition: "OK",
                    bottom_condition: "OK"
                });
            }
            frm.refresh_field("shots");
            frappe.show_alert({message: __("Added 10 OK shots"), indicator: "green"});
        }, __("Actions"));
    }
});
