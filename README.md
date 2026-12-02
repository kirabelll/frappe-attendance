# TAF Attendance for Frappe / ERPNext 14

Frappe app for importing ZKBioTime 9 attendance transactions into ERPNext Employee Checkin records. It targets the Frappe `version-14` and ERPNext `version-14` branches (the requested v14.16.0 / v14.8.0 releases).

## Install on a bench

```sh
bench get-app https://github.com/kirabelll/frappe-attendance.git --branch main
bench --site <site> install-app frappe_attendance
bench --site <site> migrate
```

Configure **TAF Attendance Settings** in the Desk: BioTime URL, username and password, plus the Employee field that holds the BioTime employee code (defaults to `attendance_device_id`). Create/link ERPNext Employees before syncing; the integration deliberately does not create payroll employees implicitly. The repository currently has a `main` branch; `version-14` is the Frappe/ERPNext compatibility target, not a published branch in this app repository.

Call `frappe_attendance.api.get_biotime_employees` to preview BioTime employees, map their employee codes onto ERPNext Employee records, and then call `frappe_attendance.api.sync_attendance`. Sync imports check-ins in chronological order and is safe to repeat: source transaction IDs are recorded to avoid duplicate imports. Frappe's scheduler can run the sync every minute when enabled in settings.

Whitelisted methods under `/api/method/frappe_attendance.api` provide connection testing, employee listing/sync, attendance sync and summary retrieval. They require an authenticated Frappe user with the configured roles; do not expose them as guest methods.

## Project analysis and scope

The repository's current backend is a Django REST service around a ZKBioTime client, with an independent React frontend. This app ports the core device connection, employee lookup, punch normalization, late detection (08:15 cutoff after a 15-minute grace period from 08:00) and daily attendance reporting into native Frappe concepts: Employee Checkin and Employee. It does not port the Django admin/database or duplicate ERPNext HR records. Device credentials belong in the singleton settings document and are encrypted using Frappe's password field handling.

## Development

Run `bench --site <site> migrate` after changing DocType JSON. Confirm the bench uses Frappe and ERPNext v14 before installation. For optional automatic sync, enable scheduler on the site with `bench --site <site> enable-scheduler`.
