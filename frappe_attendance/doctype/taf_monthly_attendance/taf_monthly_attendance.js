const MONTH_NAMES = [
	"January",
	"February",
	"March",
	"April",
	"May",
	"June",
	"July",
	"August",
	"September",
	"October",
	"November",
	"December",
];

function updateDateRange(frm) {
	if (!frm.doc.month || !frm.doc.year) {
		return;
	}
	const monthIndex = MONTH_NAMES.indexOf(frm.doc.month);
	const year = parseInt(frm.doc.year, 10);
	if (monthIndex === -1 || Number.isNaN(year) || year < 1900 || year > 2100) {
		return;
	}
	const firstDay = new Date(year, monthIndex, 1);
	const lastDay = new Date(year, monthIndex + 1, 0);
	const formatIso = (d) => {
		const mm = String(d.getMonth() + 1).padStart(2, "0");
		const dd = String(d.getDate()).padStart(2, "0");
		return `${d.getFullYear()}-${mm}-${dd}`;
	};
	frm.set_value("from_date", formatIso(firstDay));
	frm.set_value("to_date", formatIso(lastDay));
}

function runFetchAttendance(frm) {
	if (!frm.doc.month || !frm.doc.year) {
		frappe.msgprint(__("Please select both Month and Year first."));
		return;
	}
	frm.call({
		method: "fetch_attendance",
		doc: frm.doc,
		freeze: true,
		freeze_message: __("Fetching monthly attendance..."),
		callback(r) {
			frm.refresh_fields();
			const summary = r.message || {};
			frappe.show_alert({
				message: __("Fetched {0} attendance record(s) for {1} employee(s).", [
					summary.total_records || 0,
					summary.total_employees || 0,
				]),
				indicator: summary.total_records ? "green" : "orange",
			});
		},
	});
}

frappe.ui.form.on("TAF Monthly Attendance", {
	onload(frm) {
		if (frm.is_new()) {
			const now = new Date();
			if (!frm.doc.month) {
				frm.set_value("month", MONTH_NAMES[now.getMonth()]);
			}
			if (!frm.doc.year) {
				frm.set_value("year", now.getFullYear());
			}
		}
		updateDateRange(frm);
	},

	refresh(frm) {
		frm.add_custom_button(__("Fetch Attendance"), () => runFetchAttendance(frm));
		frm.set_query("employee", () => {
			if (frm.doc.department) {
				return { filters: { department: frm.doc.department } };
			}
			return {};
		});
	},

	month(frm) {
		updateDateRange(frm);
	},

	year(frm) {
		updateDateRange(frm);
	},

	department(frm) {
		if (frm.doc.employee) {
			frm.set_value("employee", "");
		}
	},

	fetch_attendance(frm) {
		runFetchAttendance(frm);
	},
});
