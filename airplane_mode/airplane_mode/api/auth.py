import frappe
from frappe import _
from frappe.utils import escape_html

# @frappe.whitelist(allow_guest=True)
# def create_user(first_name, last_name ,email, password, date_of_birth):
#     try : 
#         user = frappe.db.get("User", {"email": email})
#         if user:
#             if user.enabled:
#                 return 0, _("Already Registered")
#             else:
#                 return 0, _("Registered but disabled")
#         else :
#             if frappe.db.get_creation_count("User", 60) > 300:
#                 frappe.respond_as_web_page(
#                     _("Temporarily Disabled"),
#                     _(
#                         "Too many users signed up recently, so the registration is disabled. Please try back in an hour"
#                     ),
#                     http_status_code=429
#                 )
#             user = frappe.get_doc({
# 	            "doctype": "User",
# 	            "email": email,
# 	            "enabled": 1,  # Enable the user
# 	            "send_welcome_email": 0,  # Disable welcome email
#                 "new_password": password  # Set password
#             })
#             user.insert(ignore_permissions=True)
#             user.add_roles("Flight Passenger")
#             passenger = frappe.get_doc({
#                 "doctype": "Flight Passenger",
#                 "first_name": first_name,
#                 "last_name": last_name,
#                 "date_of_birth": date_of_birth,
#                 "owner" : user.name
#             })
            
#             passenger.insert(ignore_permissions=True)

#             frappe.db.commit()
#             return {"status": "success", "message": "User created successfully"}
#     except Exception as e :
#         return {"status": "error", "message": str(e)}

@frappe.whitelist(allow_guest=True)
def create_user(email: str, first_name: str, last_name: str, password:str, date_of_birth:str, redirect_to: str="/login") -> tuple[int, str]:
	user = frappe.db.get("User", {"email": email})
	if user:
		if user.enabled:
			return 0, _("Already Registered")
		else:
			return 0, _("Registered but disabled")
	else:
		if frappe.db.get_creation_count("User", 60) > 300:
			frappe.respond_as_web_page(
				_("Temporarily Disabled"),
				_(
					"Too many users signed up recently, so the registration is disabled. Please try back in an hour"
				),
				http_status_code=429,
			)

		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": first_name,
				"last_name" : last_name,
				"enabled": 1,
				"new_password": password,
				"send_welcome_email": 0,
				"user_type": "Website User",
			}
		)
		user.flags.ignore_permissions = True
		user.flags.ignore_password_policy = True
		user.insert()

		# set default signup role as per Portal Settings
		user.add_roles("Flight Passenger")
		frappe.set_user(user.name)
		passenger = frappe.get_doc({
                "doctype": "Flight Passenger",
                "first_name": first_name,
                "last_name": last_name,
                "date_of_birth": date_of_birth,
                "owner" : user.name
        })
		passenger.insert(ignore_permissions=True)
		frappe.set_user('Guest')
		frappe.local.response["type"] = "redirect"
		frappe.local.response["location"] = redirect_to

    
# def generate_keys(user):
# 	user_details = frappe.get_doc("User", user)
# 	api_secret = frappe.generate_hash(length=15)

# 	if not user_details.api_key:
# 		api_key = frappe.generate_hash(length=15)
# 		user_details.api_key = api_key

# 	user_details.api_secret = api_secret
# 	user_details.save()

# 	return api_secret

# @frappe.whitelist(allow_guest=True)
# def login(email, password):
#     try:
#         login_manager = frappe.auth.LoginManager()
#         login_manager.authenticate(user=email, pwd=password)
#         login_manager.post_login()

#     except frappe.exceptions.AuthenticationError:
#         frappe.clear_messages()
#         frappe.local.response["message"] = {
#             "success_key": 0,
#             "message": "Authentication error"
#         }

#         return

#     api_generate = generate_keys(frappe.session.user)
#     user = frappe.get_doc("User", frappe.session.user)

#     frappe.session.data['full_name'] = user.full_name

#     frappe.response["message"] = {
#         "success_key": 1,
#         "message": "Authentication successful",
#         "sid": frappe.session.sid,
#         "api_key": user.api_key,
#         "api_secret": api_generate,
#         "username": user.username,
#         "email": user.email,
#     }
#     frappe.local.response["type"] = "redirect"
#     frappe.local.response["location"] = frappe.response["home_page"]


@frappe.whitelist(allow_guest=True)
def login(email, password):
	try : 
		loginManager = frappe.auth.LoginManager()
		loginManager.authenticate(user=email, pwd=password)
		loginManager.post_login()
		frappe.local.response["type"] = "redirect"
		frappe.local.response["location"] = frappe.response["home_page"]
	except frappe.exceptions.AuthenticationError:
		frappe.clear_messages()
		frappe.local.response["message"] = {
            "success_key": 0,
            "message": "Authentication error"
        }
		
		return