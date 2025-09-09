// Copyright (c) 2025, Bekti and contributors
// For license information, please see license.txt

frappe.ui.form.on("Flight Passenger", {
	first_name(frm){
        frm.trigger("update_full_name")
    },

    last_name(frm){
        frm.trigger("update_full_name")
    },

    update_full_name(frm){
        frm.set_value("full_name", `${frm.doc.first_name ?? ""} ${frm.doc.last_name ?? ""}`)
    }
});
