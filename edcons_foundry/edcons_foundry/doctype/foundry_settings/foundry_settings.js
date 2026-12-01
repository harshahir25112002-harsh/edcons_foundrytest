frappe.ui.form.on("Foundry Settings", {
	refresh(frm) {
		frm.add_custom_button(__("Load Demo Data"), function() {
			frappe.confirm(
				__("This will create sample masters, heats, production entries, breakdowns, and meter readings for testing/demo. Continue?"),
				function() {
					frappe.call({
						method: "edcons_foundry.demo.load_demo_data",
						freeze: true,
						freeze_message: __("Loading Demo Data..."),
						callback(r) {
							if (r.message) {
								frappe.msgprint(r.message.message);
							}
						}
					});
				}
			);
		}, __("Actions"));
	}
});

