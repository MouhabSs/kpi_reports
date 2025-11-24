# Copyright (c) 2025, Mo.s and contributors
# For license information, please see license.txt


import frappe
from frappe.utils import getdate

def execute(filters=None):
    if not filters:
        filters = {}

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    if not from_date or not to_date:
        frappe.throw("Please select both Start Date and End Date filters.")

    # normalize and validate dates
    try:
        d_from = getdate(from_date)
        d_to = getdate(to_date)
    except Exception:
        frappe.throw("Invalid date format. Use YYYY-MM-DD.")

    if d_from > d_to:
        frappe.throw("Start Date must be on or before End Date.")

    # keep string form for DB queries (frappe expects 'YYYY-MM-DD')
    start_date = d_from.strftime("%Y-%m-%d")
    end_date = d_to.strftime("%Y-%m-%d")

    doctypes = [
        "Sales Order",
        "Sales Invoice",
        "Purchase Invoice",
        "Stock Entry",
        "Journal Entry"
    ]

    columns = get_columns()
    data = []

    users = frappe.get_all(
        "User",
        filters={"enabled": 1, "user_type": "System User"},
        fields=["name", "email"]
    )

    for user in users:
        user_email = user.email or ""
        user_name = user.name

        for doctype in doctypes:
            try:
                created = frappe.db.count(doctype, {
                    "owner": ["in", [user_email, user_name]],
                    "creation": ["between", [start_date, end_date]]
                })
                modified = frappe.db.count(doctype, {
                    "modified_by": ["in", [user_email, user_name]],
                    "modified": ["between", [start_date, end_date]]
                })
                cancelled = frappe.db.count(doctype, {
                    "docstatus": 2,
                    "modified_by": ["in", [user_email, user_name]],
                    "modified": ["between", [start_date, end_date]]
                })
                deleted = frappe.db.count("Deleted Document", {
                    "owner": ["in", [user_email, user_name]],
                    "creation": ["between", [start_date, end_date]],
                    "deleted_doctype": doctype
                })

                ratio = round((cancelled / created) * 100, 2) if created else 0

                # only show if user actually did something (create/modify/delete)
                if created > 0 or modified > 0 or deleted > 0:
                    data.append([
                        user_email or user_name,
                        f"{start_date} → {end_date}",
                        doctype,
                        created,
                        modified,
                        cancelled,
                        deleted,
                        ratio
                    ])

            except Exception as e:
                frappe.log_error(
                    message=f"Error processing {doctype} for {user_email or user_name}: {str(e)}",
                    title="KPI Report Inner Error"
                )

    chart = build_chart(data)
    return columns, data, f"KPI activity between {start_date} and {end_date}", chart


def get_columns():
    return [
        {"label": "User", "fieldname": "user_email", "fieldtype": "Data", "width": 200},
        {"label": "Date Range", "fieldname": "date_range", "fieldtype": "Data", "width": 160},
        {"label": "DocType", "fieldname": "module", "fieldtype": "Data", "width": 180},
        {"label": "Created", "fieldname": "total_created", "fieldtype": "Int", "width": 120},
        {"label": "Modified", "fieldname": "total_modified", "fieldtype": "Int", "width": 120},
        {"label": "Cancelled", "fieldname": "total_cancelled", "fieldtype": "Int", "width": 120},
        {"label": "Deleted", "fieldname": "total_deleted", "fieldtype": "Int", "width": 120},
        {"label": "Cancel Ratio (%)", "fieldname": "cancellation_ratio", "fieldtype": "Percent", "width": 140},
    ]


def build_chart(data):
    """Return KPI chart aggregated by doctype for selected date range"""
    chart_map = {}
    for row in data:
        doctype = row[2]
        created, cancelled, deleted = row[3], row[5], row[6]
        if doctype not in chart_map:
            chart_map[doctype] = {"created": 0, "cancelled": 0, "deleted": 0}
        chart_map[doctype]["created"] += created
        chart_map[doctype]["cancelled"] += cancelled
        chart_map[doctype]["deleted"] += deleted

    labels = list(chart_map.keys())
    chart = {
        "data": {
            "labels": labels,
            "datasets": [
                {"name": "Created", "values": [chart_map[d]["created"] for d in labels]},
                {"name": "Cancelled", "values": [chart_map[d]["cancelled"] for d in labels]},
                {"name": "Deleted", "values": [chart_map[d]["deleted"] for d in labels]}
            ]
        },
        "type": "bar",
        "colors": ["#4caf50", "#f44336", "#9e9e9e"]
    }
    return chart









# import frappe
# from frappe.utils import get_last_day

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")

#     if not from_date or not to_date:
#         frappe.throw("Please select both from_date and to_date filters.")

#     start_date = f"{to_date}-{from_date}-01"
#     end_date = get_last_day(start_date)

#     doctypes = [
#         "Sales Order",
#         "Sales Invoice",
#         "Purchase Invoice",
#         "Stock Entry",
#         "Journal Entry"
#     ]

#     columns = get_columns()
#     data = []

#     users = frappe.get_all(
#         "User",
#         filters={"enabled": 1, "user_type": "System User"},
#         fields=["name", "email"]
#     )

#     for user in users:
#         user_email = user.email or ""
#         user_name = user.name

#         for doctype in doctypes:
#             created = frappe.db.count(doctype, {
#                 "owner": ["in", [user_email, user_name]],
#                 "creation": ["between", [start_date, end_date]]
#             })
#             modified = frappe.db.count(doctype, {
#                 "modified_by": ["in", [user_email, user_name]],
#                 "modified": ["between", [start_date, end_date]]
#             })
#             cancelled = frappe.db.count(doctype, {
#                 "docstatus": 2,
#                 "modified_by": ["in", [user_email, user_name]],
#                 "modified": ["between", [start_date, end_date]]
#             })
#             deleted = frappe.db.count("Deleted Document", {
#                 "owner": ["in", [user_email, user_name]],
#                 "creation": ["between", [start_date, end_date]],
#                 "deleted_doctype": doctype
#             })

#             ratio = round((cancelled / created) * 100, 2) if created else 0

#             if created > 0 or modified > 0 or deleted > 0:
#                 data.append([
#                     user_email or user_name,
#                     f"{from_date}-{to_date}",
#                     doctype,
#                     created,
#                     modified,
#                     cancelled,
#                     deleted,
#                     ratio
#                 ])

#     chart = build_chart(data)
#     return columns, data, "from_dately KPI summary", chart


# def get_columns():
#     return [
#         {"label": "User", "fieldname": "user_email", "fieldtype": "Data", "width": 200},
#         {"label": "from_date/to_date", "fieldname": "from_date_to_date", "fieldtype": "Data", "width": 100},
#         {"label": "DocType", "fieldname": "module", "fieldtype": "Data", "width": 180},
#         {"label": "Created", "fieldname": "total_created", "fieldtype": "Int", "width": 120},
#         {"label": "Modified", "fieldname": "total_modified", "fieldtype": "Int", "width": 120},
#         {"label": "Cancelled", "fieldname": "total_cancelled", "fieldtype": "Int", "width": 120},
#         {"label": "Deleted", "fieldname": "total_deleted", "fieldtype": "Int", "width": 120},
#         {"label": "Cancel Ratio (%)", "fieldname": "cancellation_ratio", "fieldtype": "Percent", "width": 140},
#     ]


# def build_chart(data):
#     """Return a line chart in Frappe's native format."""
#     # Aggregate totals by from_date
#     chart_map = {}
#     for row in data:
#         from_date_to_date = row[1]
#         created, cancelled, deleted = row[3], row[5], row[6]
#         if from_date_to_date not in chart_map:
#             chart_map[from_date_to_date] = {"created": 0, "cancelled": 0, "deleted": 0}
#         chart_map[from_date_to_date]["created"] += created
#         chart_map[from_date_to_date]["cancelled"] += cancelled
#         chart_map[from_date_to_date]["deleted"] += deleted

#     labels = sorted(chart_map.keys())
#     datasets = {
#         "Created": [chart_map[m]["created"] for m in labels],
#         "Cancelled": [chart_map[m]["cancelled"] for m in labels],
#         "Deleted": [chart_map[m]["deleted"] for m in labels],
#     }

#     # Build chart
#     chart = {
#         "data": {
#             "labels": labels,
#             "datasets": [
#                 {"name": "Created", "values": datasets["Created"]},
#                 {"name": "Cancelled", "values": datasets["Cancelled"]},
#                 {"name": "Deleted", "values": datasets["Deleted"]}
#             ]
#         },
#         "type": "bar",  # You can also try "line" or "percentage"
#         "colors": ["#4caf50", "#f44336", "#9e9e9e"]
#     }
#     return chart







# Testing code for KPI Report - currently disabled 
# import frappe
# from frappe.utils import get_last_day

# def execute(filters=None):
#     try:
#         if not filters:
#             filters = {}

#         from_date = filters.get("from_date")
#         to_date = filters.get("to_date")

#         if not from_date or not to_date:
#             frappe.throw("Please select both from_date and to_date filters.")

#         start_date = f"{to_date}-{from_date}-01"
#         end_date = get_last_day(start_date)

#         doctypes = ["Sales Order"]
#         columns = get_columns()
#         data = []

#         # --- Hard-coded known user test (since we confirmed it works in console)
#         test_users = ["Administrator", "admin@example.com"]

#         for doctype in doctypes:
#             created = frappe.db.count(doctype, {
#                 "owner": ["in", test_users],
#                 "creation": ["between", [start_date, end_date]]
#             })
#             modified = frappe.db.count(doctype, {
#                 "modified_by": ["in", test_users],
#                 "modified": ["between", [start_date, end_date]]
#             })
#             cancelled = frappe.db.count(doctype, {
#                 "docstatus": 2,
#                 "modified": ["between", [start_date, end_date]]
#             })
#             deleted = frappe.db.count("Deleted Document", {
#                 "owner": ["in", test_users],
#                 "creation": ["between", [start_date, end_date]],
#                 "deleted_doctype": doctype
#             })

#             ratio = round((cancelled / created) * 100, 2) if created else 0

#             if any([created, modified, cancelled, deleted]):
#                 data.append([
#                     "Administrator",
#                     f"{from_date}-{to_date}",
#                     doctype,
#                     created,
#                     modified,
#                     cancelled,
#                     deleted,
#                     ratio
#                 ])

#         return columns, data

#     except Exception as e:
#         frappe.log_error(message=str(e), title="KPI Report Fatal Error")
#         frappe.throw(f"KPI Report failed: {str(e)}")

# def get_columns():
#     return [
#         {"label": "User", "fieldname": "user_email", "fieldtype": "Data", "width": 200},
#         {"label": "from_date/to_date", "fieldname": "from_date_to_date", "fieldtype": "Data", "width": 100},
#         {"label": "DocType", "fieldname": "module", "fieldtype": "Data", "width": 180},
#         {"label": "Created", "fieldname": "total_created", "fieldtype": "Int", "width": 120},
#         {"label": "Modified", "fieldname": "total_modified", "fieldtype": "Int", "width": 120},
#         {"label": "Cancelled", "fieldname": "total_cancelled", "fieldtype": "Int", "width": 120},
#         {"label": "Deleted", "fieldname": "total_deleted", "fieldtype": "Int", "width": 120},
#         {"label": "Cancel Ratio (%)", "fieldname": "cancellation_ratio", "fieldtype": "Percent", "width": 140},
#     ]
