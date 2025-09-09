// Copyright (c) 2025, Bekti and contributors
// For license information, please see license.txt

frappe.ui.form.on("Airplane Flight", {
	refresh(frm) {

	},
    source_airport: function(frm) {
        frm.set_query("gate_number", function() {
            return {
                filters: {
                    airport: frm.doc.source_airport
                }
            };
        });
    },
    gate_number: function(frm) {
        console.log("gate number change")
        if (frm.doc.gate_number) {
            frappe.call({
                method: "airplane_mode.airplane_mode.api.utils.check_gate_status",
                args: {
                    gate: frm.doc.gate_number,
                    airport: frm.doc.source_airport
                },
                callback: function(r) {
                    if (r.message && r.message != "Available") {
                        frappe.confirm(
                            `Gate ${frm.doc.gate_number} is currently ${r.message}. Do you still want to assign it?`,
                            function() {},
                            function() {
                                frm.set_value("gate_number", "");
                            }
                        );
                    }
                }
            });
        }
    },
});
