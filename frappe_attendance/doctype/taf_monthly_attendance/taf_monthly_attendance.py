import frappe
from frappe import _
from frappe.model.document import Document

from frappe_attendance.api import build_attendance_summary, get_month_date_range


class TAFMonthlyAttendance(Document):
    def validate(self):
        self._set_date_range()
        self._update_summary_totals()

    def _set_date_range(self):
        if not self.month or not self.year:
            return
        self.from_date, self.to_date = get_month_date_range(self.month, self.year)

    def _update_summary_totals(self):
        records = self.attendance_records or []
        self.total_records = len(records)
        self.total_employees = len({row.employee for row in records if row.employee})
        self.total_late_records = sum(1 for row in records if (row.late_minutes or 0) > 0)

    @frappe.whitelist()
    def fetch_attendance(self):
        """Populate monthly attendance records for the selected month, year, department, and employee."""
        if not self.month or not self.year:
            frappe.throw(_("Please select both Month and Year before fetching attendance"))

        self._set_date_range()
        rows = build_attendance_summary(
            self.from_date,
            self.to_date,
            employee=self.employee,
            department=self.department,
        )

        self.set("attendance_records", [])
        for row in rows:
            self.append(
                "attendance_records",
                {
                    "employee": row["employee"],
                    "employee_name": row["employee_name"],
                    "department": row["department"],
                    "attendance_date": row["date"],
                    "clock_in": row["clock_in"],
                    "clock_out": row["clock_out"],
                    "working_hours": row["working_hours"],
                    "late_minutes": row["late_minutes"],
                    "status": row["status"],
                },
            )

        self._update_summary_totals()
        return {
            "total_records": self.total_records,
            "total_employees": self.total_employees,
            "total_late_records": self.total_late_records,
        }
