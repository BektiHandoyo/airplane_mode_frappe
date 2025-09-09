// Copyright (c) 2025, Bekti and contributors
// For license information, please see license.txt

frappe.ui.form.on("Airline", {
	refresh(frm) {
        // console.log(frm.doc.website)
        const ariline_web_link = frm.doc.website
        console.log(ariline_web_link)
        if(ariline_web_link){
            frm.add_web_link(ariline_web_link, "Visit Website")
        }
	},
});
