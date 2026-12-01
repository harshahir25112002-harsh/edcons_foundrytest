frappe.ui.form.on("Chemical Analysis Report", {
    c_pct(frm)  { frm.trigger("calc_ce"); },
    si_pct(frm) { frm.trigger("calc_ce"); },
    p_pct(frm)  { frm.trigger("calc_ce"); },
    calc_ce(frm) {
        const c  = frm.doc.c_pct  || 0;
        const si = frm.doc.si_pct || 0;
        const p  = frm.doc.p_pct  || 0;
        frm.set_value("ce_pct", Math.round((c + (si + p) / 4.3) * 1000) / 1000);
    },
    heat(frm) {
        if (frm.doc.heat) {
            frappe.db.get_value("Furnace Heat", frm.doc.heat,
                ["c_pct","si_pct","ce_pct","grade"], function(v) {
                    if (v.c_pct)  frm.set_value("c_pct",  v.c_pct);
                    if (v.si_pct) frm.set_value("si_pct", v.si_pct);
                    if (v.ce_pct) frm.set_value("ce_pct", v.ce_pct);
                    if (v.grade)  frm.set_value("grade",  v.grade);
                }
            );
        }
    }
});
