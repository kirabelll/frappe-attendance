# TAF Attendance for Frappe / ERPNext 14

Frappe app for importing ZKBioTime 9 attendance transactions into ERPNext Employee Checkin records. It targets the Frappe `version-14` and ERPNext `version-14` branches (the requested v14.16.0 / v14.8.0 releases).

## ⚡ Prerequisites

**Node.js ≥ 18 required** (Frappe v14+ dropped support for Node 12/14)

```bash
# Quick fix - install Node 18 via nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
source ~/.bashrc
nvm install 18
nvm use 18
```

Or use the provided setup script:
```bash
./setup_bench.sh
```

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

---

## 🐳 Docker Alternative (if stuck on Node 12 host)

```bash
# Build with Node 18 inside container (RECOMMENDED)
docker build -t frappe-attendance .

# Run bench commands inside container
docker run --rm -v $(pwd):/workspace frappe-attendance bench build --app frappe_attendance
```

---

## ⚠️ Node.js 12 Support (UNSUPPORTED, USE AT OWN RISK)

**Frappe v14+ officially dropped Node 12 support (EOL April 2022).** This app targets Frappe v14.

If you **must** use Node 12, you have two options:

### Option A: Patch Frappe to v13 (last Node 12 compatible)

```bash
# On your bench server (/home/frappe/frappe-bench):
cd /home/frappe/frappe-bench

# Switch frappe to version-13 branch
bench switch-to-branch version-13 frappe
bench setup requirements
bench build

# Then install this app
bench get-app https://github.com/kirabelll/frappe-attendance
bench --site <site> install-app frappe_attendance
```

### Option B: Force-patch Node 12 compatibility (fragile)

```bash
# On your bench server:
cd /home/frappe/frappe-bench

# Run the patch script from this repo
curl -sSL https://raw.githubusercontent.com/kirabelll/frappe-attendance/main/patch_node12.sh | bash

# Or manually apply patch
patch -p1 < /path/to/frappe-attendance/node12_patch.patch
bench build --app frappe
bench build --app frappe_attendance
```

### Option C: Docker with Node 12 (isolated build)

```bash
# Build using Node 12 container
docker build -f Dockerfile.node12 -t frappe-attendance:node12 .

# Run build inside container
docker run --rm -v /home/frappe/frappe-bench:/workspace frappe-attendance:node12 \
  bash -c "cd /workspace && bench build --app frappe_attendance"
```

**Known issues with Node 12:**
- Vue 3 not supported (must use Vue 2)
- Webpack 5+ has limited support
- Many dependencies have CVEs
- `bench build` may fail on optional chaining, nullish coalescing
- No security updates since April 2022

**Recommendation:** Upgrade to Node 18 LTS. It's a 5-minute fix that avoids all these issues.
