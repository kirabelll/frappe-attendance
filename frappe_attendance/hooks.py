app_name = "frappe_attendance"
app_title = "TAF Attendance"
app_publisher = "TAF"
app_description = "ZKBioTime attendance integration for ERPNext"
app_email = "support@example.com"
app_license = "MIT"

required_apps = ["erpnext"]

app_include_js = []
doctype_js = {}

fixtures = []

doc_events = {}

scheduler_events = {
    "all": ["frappe_attendance.tasks.sync_attendance"],
}

website_route_rules = []
