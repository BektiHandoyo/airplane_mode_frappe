import frappe

def execute():
    airplane_tickets = frappe.db.get_all("Airplane Ticket", fields=["name", "flight"])

    tickets_by_flight = {}
    for t in airplane_tickets:
        tickets_by_flight.setdefault(t["flight"], []).append(t["name"])

    for flight_id, ticket_names in tickets_by_flight.items():
        flight = frappe.get_doc("Airplane Flight", flight_id)
        airplane = frappe.get_doc("Airplane", flight.airplane)
        capacity = airplane.capacity
        
        seat_columns = ['A', 'B', 'C', 'D', 'E']
        total_rows = (capacity + 4) // 5
        all_possible_seats = [
            f"{row}{col}" for row in range(1, total_rows + 1) for col in seat_columns
        ][:capacity]

        existing_seats = frappe.get_all(
            "Airplane Ticket",
            filters={"flight": flight_id, "seat": ["is", "set"]},
            fields=["seat"]
        )
        taken_seats = set([d["seat"] for d in existing_seats])

        seat_index = 0
        for ticket_name in ticket_names:
            while seat_index < len(all_possible_seats) and all_possible_seats[seat_index] in taken_seats:
                seat_index += 1

            if seat_index >= len(all_possible_seats):
                frappe.log_error("Kapasitas melebihi jumlah kursi yang tersedia", "Seat Assignment Error")
                break

            ticket = frappe.get_doc("Airplane Ticket", ticket_name)
            ticket.seat = all_possible_seats[seat_index]
            ticket.save()
            taken_seats.add(ticket.seat)
            seat_index += 1

    frappe.db.commit()
