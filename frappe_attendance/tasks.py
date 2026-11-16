import frappe


def sync_attendance():
    """Scheduled import; disabled by default in TAF Attendance Settings."""
    if not frappe.db.get_single_value("TAF Attendance Settings", "sync_enabled"):
        return
    from frappe_attendance.api import sync_attendance as run_sync
    try:
        run_sync()
    except Exception:
        frappe.log_error(frappe.get_traceback(), "Scheduled BioTime attendance sync failed")
