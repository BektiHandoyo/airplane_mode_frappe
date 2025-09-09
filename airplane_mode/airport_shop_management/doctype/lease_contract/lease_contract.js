// Copyright (c) 2025, Bekti and contributors
// For license information, please see license.txt

frappe.ui.form.on("Lease Contract", {
	refresh(frm) {
        if (frm.doc.docstatus == 0){
            frm.set_into("Submit this document to activate this contract")
        }

        // if(frm.doc.docstatus == 1){        
        //     frm.add_custom_button(__("Cancel Contract"), function(){
        //         let d = new frappe.ui.Dialog({
        //             title: __("Cancel Contract"),
        //             fields: [
        //                 {
        //                     label: "Cancellation Type",
        //                     fieldname: "cancellation_type",
        //                     fieldtype: "Select",
        //                     options: ["Termination", "Amendment"],
        //                     reqd: 1
        //                 },
        //                 {
        //                     label: "Cancellation Detail",
        //                     fieldname: "cancellation_detail",
        //                     fieldtype: "Small Text",
        //                     depends_on: "eval:doc.cancellation_type=='Amendment'",
        //                     mandatory_depends_on: "eval:doc.cancellation_type=='Amendment'"
        //                 }
        //             ],
        //             primary_action_label: "Submit",
        //             primary_action(values) {
        //                 frappe.model.set_value(frm.doctype, frm.docname, "cancellation_reason", values.cancellation_type);
        //                 frappe.model.set_value(frm.doctype, frm.docname, "cancel_detail", values.cancellation_detail);
        //                 frm.save("Cancel")

        //                 d.hide();
        //             }
        //         })
        //         d.show()
        //     })
        // }
        if(frm.doc.docstatus == 1){
            if(frm.doc.status == "Active"){
                frm.add_custom_button(__("Cancel Contract"), function(){
                    let d = new frappe.ui.Dialog({
                        'title' : __("Cancel Contract"),
                        'fields' : [
                            {
                                label: "Cancellation Type",
                                fieldname: "cancellation_type",
                                fieldtype: "Select",
                                options: ["Termination", "Amendment"],
                                reqd: 1
                            },
                            {
                                label: "Cancellation Detail",
                                fieldname: "cancellation_detail",
                                fieldtype: "Small Text",
                                depends_on: "eval:doc.cancellation_type=='Amendment'",
                                mandatory_depends_on: "eval:doc.cancellation_type=='Amendment'"
                            }
                        ],
                        'primary_action_label': "Submit",
                        'primary_action' : function(values) {
                            frappe.model.set_value(frm.doctype, frm.docname, "cancellation_reason", values.cancellation_type);
                            frappe.model.set_value(frm.doctype, frm.docname, "cancel_detail", values.cancellation_detail);
                            if(values.cancellation_type == 'Termination'){
                                frappe.model.set_value(frm.doctype, frm.docname, "status", "Terminated")
                                frm.save("Cancel")
                            } else {
                                frappe.model.set_value(frm.doctype, frm.docname, "status", "Under Review")
                                frm.save("Update")

                                frappe.show_alert({
                                    message:__(`Your amendment will be reviewed by airport authority`),
                                    indicator:'blue'
                                }, 5);
                            }

                            d.hide();
                        }
                    })
                    d.show()
                    
                })                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  
            }

            if(frm.doc.status == "Under Review"){
                frm.add_custom_button(__("Accept"), function(){
                    frappe.call({
                        method: "airplane_mode.airport_shop_management.api.utils.accept_amendment",
                        args: {
                            contract: frm.doc.name
                        },
                        callback: function (r) {
                            if (r.message && r.message.new_contract) {
                                frappe.set_route("Form", "Lease Contract", r.message.new_contract);
                            }
                        }
                    });
                }, __("Actions"))

                frm.add_custom_button(__("Decline"), function(){
                    frappe.model.set_value(cur_frm.doctype, cur_frm.docname, "status", "Active")
                    frappe.model.set_value(cur_frm.doctype, cur_frm.docname, "cancellation_reason", "")
                    frappe.model.set_value(cur_frm.doctype, cur_frm.docname, "cancel_detail", "")                  
                    frm.save("Update")
                }, __("Actions"))
            }
        }
	},

    status(frm){
        if (frm.doc.status == "Under Review"){
            $.each(frm.meta.fields, function(i, field) {
                frm.set_df_property(field.fieldname, 'read_only', 1);
            });
        }
    }  
});
