// Copyright (c) 2025, Mo.s and contributors
// For license information, please see license.txt

frappe.query_reports["KPI Report"] = {
    "filters": [
      {
            fieldname: "from_date",
            label: __("Start Date"),
            fieldtype: "Date",
            reqd: 1,
            default: frappe.datetime.month_start()  // sets to the first day of current month
        },
        {
            fieldname: "to_date",
            label: __("End Date"),
            fieldtype: "Date",
            reqd: 1,
            default: frappe.datetime.month_end()  // sets to the last day of current month
        }  
    ],
    on_change: function() {
        // noop - Frappe doesn't have built-in on_change for report filters,
        // do validation in backend. This placeholder shows validation belongs to Python.
    }
};
