"""Authenticated API methods for BioTime and ERPNext attendance."""
import json
from datetime import datetime, timedelta

import frappe
from frappe import _
from frappe.utils import get_datetime, now_datetime

from frappe_attendance.biotime import BioTimeClient, BioTimeError


def _settings():
    settings = frappe.get_single("TAF Attendance Settings")
    if not settings.biotime_url or not settings.username:
        frappe.throw(_("Configure BioTime URL and username in TAF Attendance Settings"))
    return settings


def _client():
    settings = _settings()
    password = settings.get_password("password")
    return BioTimeClient(settings.biotime_url, settings.username, password)


def _require_hr():
    if frappe.session.user == "Guest":
        frappe.throw(_("Login is required"), frappe.PermissionError)
    if frappe.session.user != "Administrator" and not frappe.has_role(["System Manager", "HR Manager"]):
        frappe.throw(_("System Manager or HR Manager role is required"), frappe.PermissionError)


@frappe.whitelist()
def test_connection():
    _require_hr()
    client = _client()
    client.authenticate()
    return {"success": True, "server": client.base_url}


@frappe.whitelist()
def get_biotime_employees():
    _require_hr()
    return _client().get_employees()


@frappe.whitelist()
def sync_employees():
    """Link BioTime employees to existing ERPNext Employee records by code."""
    _require_hr()
    settings = _settings()
    field = settings.employee_code_field
    if not frappe.get_meta("Employee").has_field(field):
        frappe.throw(_("Employee field {0} does not exist").format(field))
    synced, unmatched = 0, []
    for person in _client().get_employees():
        code = str(person.get("emp_code") or "").strip()
        if not code:
            continue
        employee = frappe.db.get_value("Employee", {field: code}, "name")
        if not employee:
            unmatched.append(code)
            continue
        synced += 1
    return {"synced": synced, "unmatched_employee_codes": unmatched}


@frappe.whitelist()
def sync_attendance(start=None, end=None):
    """Import device punches as standard ERPNext Employee Checkin records."""
    _require_hr()
    settings = _settings()
    end_dt = get_datetime(end) if end else now_datetime()
    start_dt = get_datetime(start) if start else end_dt - timedelta(hours=int(settings.sync_lookback_hours or 48))
    if start_dt > end_dt:
        frappe.throw(_("Start must be before end"))
    records = _client().get_transactions(start_dt, end_dt)
    field = settings.employee_code_field
    meta = frappe.get_meta("Employee")
    if not meta.has_field(field):
        frappe.throw(_("Employee field {0} does not exist").format(field))
    imported, skipped = 0, 0
    for record in records:
        code = str(record.get("emp_code") or "").strip()
        source_id = record.get("id") or record.get("transaction_id")
        punch_text = record.get("punch_time")
        if not code or not source_id or not punch_text:
            skipped += 1
            continue
        source_id = str(source_id)
        if frappe.db.exists("TAF BioTime Transaction", source_id):
            skipped += 1
            continue
        employee = frappe.db.get_value("Employee", {field: code}, "name")
        if not employee:
            skipped += 1
            continue
        punch_dt = get_datetime(punch_text)
        state = str(record.get("punch_state", ""))
        log_type = _log_type(state, punch_dt, settings.late_threshold)
        checkin = frappe.get_doc({
            "doctype": "Employee Checkin",
            "employee": employee,
            "time": punch_dt,
            "log_type": log_type,
            "device_id": str(record.get("terminal_sn") or record.get("device_id") or "BioTime"),
        }).insert(ignore_permissions=True)
        frappe.get_doc({
            "doctype": "TAF BioTime Transaction",
            "source_id": source_id,
            "employee": employee,
            "punch_time": punch_dt,
            "punch_state": state,
            "device_id": str(record.get("terminal_sn") or record.get("device_id") or ""),
            "raw_payload": json.dumps(record, default=str),
            "employee_checkin": checkin.name,
        }).insert(ignore_permissions=True)
        imported += 1
    return {"imported": imported, "skipped": skipped, "start": str(start_dt), "end": str(end_dt)}


def _log_type(state, punch_dt, late_threshold):
    state = state.strip().lower()
    if state in ("1", "out", "check out", "clock out", "auto check out"):
        return "OUT"
    if state in ("0", "in", "check in", "clock in", "auto check in"):
        return "IN"
    threshold = get_datetime(punch_dt).replace(hour=8, minute=30, second=0, microsecond=0)
    if late_threshold:
        parsed = get_datetime("2000-01-01 " + str(late_threshold))
        threshold = threshold.replace(hour=parsed.hour, minute=parsed.minute)
    return "IN" if punch_dt.hour < 12 else "OUT"


@frappe.whitelist()
def attendance_summary(start_date=None, end_date=None, employee=None):
    """Return daily first-in/last-out summaries from native Employee Checkins."""
    _require_hr()
    start_date = start_date or str(now_datetime().date())
    end_date = end_date or start_date
    filters = [["time", ">=", start_date + " 00:00:00"], ["time", "<=", end_date + " 23:59:59"]]
    if employee:
        filters.append(["employee", "=", employee])
    rows = frappe.get_all("Employee Checkin", filters=filters,
        fields=["employee", "time", "log_type", "device_id"], order_by="employee asc, time asc")
    grouped = {}
    for row in rows:
        day = str(row.time.date())
        key = (row.employee, day)
        summary = grouped.setdefault(key, {"employee": row.employee, "date": day, "clock_in": None, "clock_out": None, "late_minutes": 0})
        if row.log_type == "IN" and summary["clock_in"] is None:
            summary["clock_in"] = str(row.time.time())
            settings = _settings()
            threshold = str(settings.late_threshold or "08:30:00")
            if summary["clock_in"] > threshold:
                actual = get_datetime("2000-01-01 " + summary["clock_in"])
                limit = get_datetime("2000-01-01 " + threshold)
                summary["late_minutes"] = max(0, int((actual - limit).total_seconds() // 60))
        if row.log_type == "OUT":
            summary["clock_out"] = str(row.time.time())
    return list(grouped.values())
