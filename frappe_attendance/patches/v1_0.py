import frappe


def update_default_late_threshold():
    """Move the previous default cutoff from 08:30 to 08:15, preserving overrides."""
    old_value = frappe.db.get_single_value("TAF Attendance Settings", "late_threshold")
    if str(old_value) == "08:30:00":
        frappe.db.set_single_value("TAF Attendance Settings", "late_threshold", "08:15:00")
