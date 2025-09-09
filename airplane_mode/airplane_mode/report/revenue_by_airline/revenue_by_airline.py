# Copyright (c) 2025, Bekti and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters: dict | None = None):
	"""Return columns and data for the report.

	This is the main entry point for the report. It accepts the filters as a
	dictionary and should return columns and data. It is called by the framework
	every time the report is refreshed or a filter is updated.
	"""
	columns = get_columns()
	data = get_data()

	chart_data = {
		"data" : {
			"labels" : [x["airline"] for x in data],
			"datasets" : [{"values":[x["total_revenue"] for x in data]}]
		},
		"type":"donut"
	}

	profit = sum([x["total_revenue"] for x in data])

	report_summary = [{
		"value": profit,
		"indicator": "Green" if profit > 0 else "Red",
		"label": _("Total Profit This Year"),
		"datatype": "Currency",
	}]

	return columns, data, "This is Message Placeholder", chart_data, report_summary


def get_columns() -> list[dict]:
	"""Return columns for the report.

	One field definition per column, just like a DocType field definition.
	"""
	return [
		{
			"label": "Airline",
			"fieldname": "airline",
			"fieldtype": "Link",
			"options" : "Airline",
			"width" : "300"
		},
		{
			"label": "Revenue",
			"fieldname": "total_revenue",
			"fieldtype": "Currency",
			"width" : "300"
		},
	]


def get_data() -> list[list]:
	"""Return data for the report.

	The report data is a list of rows, with each row being a list of cell values.
	"""
	# data = {}

	# for airline in frappe.get_all("Airline") :
	# 	data[airline["name"]] = []
	
	# flights_revenue = frappe.get_all("Airplane Ticket", fields=["SUM(total_ammount) as total_revenue", "flight"], group_by="flight")

	# for d in data : 
	# 	for flight in flights_revenue:
	# 		airline_flight = frappe.db.get_value("Airplane Flight", flight.flight, "airplane.airline")
	# 		if airline_flight == d :
	# 			data[d].append(flight.total_revenue)
    
	# formated_data = []
	# for d in data :
	# 	formated_obj = {}
	# 	formated_obj["airline"] = d
	# 	formated_obj["total_revenue"] = sum(data[d])
	# 	formated_data.append(formated_obj)
	
	data = {a.name: [] for a in frappe.get_all("Airline")}

    # Ambil semua revenue per flight
	flights_revenue = frappe.get_all(
        "Airplane Ticket",
        fields=["SUM(total_ammount) AS total_revenue", "flight"],
        group_by="flight"
    )

    # Ambil mapping flight → airline sekali saja
	flight_to_airline = {
        f.name: f.airline
        for f in frappe.get_all(
            "Airplane Flight",
            fields=["name", "airplane.airline"]
        )
    }

    # Isi data airline
	for fr in flights_revenue:
		airline = flight_to_airline.get(fr.flight)
		if airline in data:
			data[airline].append(fr.total_revenue or 0)

    # Format hasil akhir
	formated_data = [
        {"airline": airline, "total_revenue": sum(revenues)}
        for airline, revenues in data.items()
    ]
		
	return formated_data
