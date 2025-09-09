// Copyright (c) 2025, Bekti and contributors
// For license information, please see license.txt

frappe.ui.form.on("Airplane Ticket", {
	refresh(frm) {
        frm.add_custom_button(__("Assign Seat"), function(){
            let assign_seat_dialod = new frappe.ui.Dialog({
                title : "Assign Your Seat",
                fields: [
                    {
                        label: 'Seat',
                        fieldname: 'seat',
                        fieldtype: 'Data'
                    },
                ],
                size : "small",
                primary_action_label: 'Assign',
                primary_action(value){
                    frm.set_value("seat", value["seat"].toUpperCase())
                    assign_seat_dialod.hide()
                }
            })
            assign_seat_dialod.show()
        }, __("Actions"))
	},


    validate: async (frm) => {
        if (frm.doc.status == "Boarded" && frm.doc.docstatus < 1) {
            let prompt = new Promise((resolve, reject) => {
                frappe.confirm(
                    "This ticket's status will be changed to 'Boarded' and cannot be changed.\nAre you sure you want to proceed?",
                    () => resolve(),
                    () => reject()
                );
            });
            await prompt.then(
                () => {}, 
                () => {
                    frappe.validated = false;
                }
            );
        }
    }
});
