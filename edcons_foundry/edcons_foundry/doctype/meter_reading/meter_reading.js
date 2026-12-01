frappe.ui.form.on("Meter Reading", {
    meter_type(frm) { frm.trigger("fetch_prev"); },
    date(frm)       { frm.trigger("fetch_prev"); },
    async fetch_prev(frm) {
        if (!frm.doc.meter_type || !frm.doc.date) return;
        const r = await frappe.call({
            method: "frappe.client.get_list",
            args: {
                doctype: "Meter Reading",
                filters: [["meter_type","=",frm.doc.meter_type],["date","<",frm.doc.date]],
                fields: ["kwh_reading"],
                order_by: "date desc, creation desc",
                limit: 1
            }
        });
        const prev = r.message && r.message[0] ? r.message[0].kwh_reading : 0;
        frm.set_value("previous_reading", prev);
        const consumed = (frm.doc.kwh_reading || 0) - prev;
        frm.set_value("kwh_consumed", Math.max(0, consumed));
    },
    kwh_reading(frm) {
        const consumed = (frm.doc.kwh_reading || 0) - (frm.doc.previous_reading || 0);
        frm.set_value("kwh_consumed", Math.max(0, consumed));
    }
});
