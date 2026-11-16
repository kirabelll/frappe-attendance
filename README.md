# TAF Attendance for Frappe / ERPNext 14

Frappe app for importing ZKBioTime 9 attendance transactions into ERPNext Employee Checkin records. It targets the Frappe `version-14` and ERPNext `version-14` branches (the requested v14.16.0 / v14.8.0 releases).

## Install on a bench

```sh
bench get-app <repository-url> --branch version-14
bench --site <site> install-app frappe_attendance
bench --site <site> migrate
```

Configure **TAF Attendance Settings** in the Desk: BioTime URL, username and password, plus the Employee field that holds the BioTime employee code (defaults to `attendance_device_id`). Create/link ERPNext Employees before syncing; the integration deliberately does not create payroll employees implicitly.

Use **Fetch Employees** to preview BioTime employees, map their employee codes onto ERPNext Employee records, and then run **Sync Attendance**. Sync imports check-ins in chronological order and is safe to repeat: source transaction IDs are recorded to avoid duplicate imports. Frappe's scheduler can run the sync every minute when enabled in settings.

Whitelisted methods under `/api/method/frappe_attendance.api` provide connection testing, employee listing/sync, attendance sync and summary retrieval. They require an authenticated Frappe user with the configured roles; do not expose them as guest methods.

## Project analysis and scope

The repository's current backend is a Django REST service around a ZKBioTime client, with an independent React frontend. This app ports the core device connection, employee lookup, punch normalization, late detection (08:30 default) and daily attendance reporting into native Frappe concepts: Employee Checkin and Employee. It does not port the Django admin/database or duplicate ERPNext HR records. Device credentials belong in the singleton settings document and are encrypted using Frappe's password field handling.

## Development

Run `bench --site <site> migrate` after changing DocType JSON. Confirm the bench uses Frappe and ERPNext v14 before installation. For optional automatic sync, enable scheduler on the site with `bench --site <site> enable-scheduler`.
