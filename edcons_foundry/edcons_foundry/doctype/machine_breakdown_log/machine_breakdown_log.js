frappe.ui.form.on("Machine Breakdown Log", {
    refresh(frm) {
        if (frm.doc.status === "Open") {
            frm.add_custom_button(__("Mark Closed"), function() {
                frm.set_value("status", "Closed");
                frm.set_value("time_of_completion", frappe.datetime.now_time());
                frm.save();
            }, __("Actions"));
        }
    },
    time_of_completion(frm) {
        if (frm.doc.time_of_breakdown && frm.doc.time_of_completion) {
            const start = frappe.datetime.str_to_obj("2000-01-01 " + frm.doc.time_of_breakdown);
            const end   = frappe.datetime.str_to_obj("2000-01-01 " + frm.doc.time_of_completion);
            const hrs   = (end - start) / 3600000;
            frm.set_value("downtime_hours", Math.max(0, Math.round(hrs * 100) / 100));
        }
    }
});
