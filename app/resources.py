from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from sqlalchemy import Float, Integer

from . import models


@dataclass(frozen=True)
class Field:
    name: str
    label: str
    input_type: str = "text"
    required: bool = False
    choices: tuple[str, ...] = ()


@dataclass(frozen=True)
class Resource:
    key: str
    title: str
    model: type
    fields: tuple[Field, ...]
    columns: tuple[str, ...]


RESOURCES: dict[str, Resource] = {
    "users": Resource(
        "users",
        "Users",
        models.User,
        (
            Field("full_name", "Full Name", required=True),
            Field("email", "Email", "email", True),
            Field("phone", "Phone"),
            Field("role", "Role", choices=("admin", "resident", "staff")),
        ),
        ("id", "full_name", "email", "phone", "role", "created_at"),
    ),
    "apartments": Resource(
        "apartments",
        "Apartments",
        models.Apartment,
        (
            Field("unit_number", "Unit Number", required=True),
            Field("floor", "Floor", "number", True),
            Field("bedrooms", "Bedrooms", "number"),
            Field("status", "Status", choices=("occupied", "vacant", "maintenance")),
        ),
        ("id", "unit_number", "floor", "bedrooms", "status"),
    ),
    "residents": Resource(
        "residents",
        "Residents",
        models.Resident,
        (
            Field("user_id", "User ID", "number"),
            Field("apartment_id", "Apartment ID", "number"),
            Field("move_in_date", "Move In Date", "date"),
            Field("emergency_contact", "Emergency Contact"),
        ),
        ("id", "user_id", "apartment_id", "move_in_date", "emergency_contact"),
    ),
    "maintenance-requests": Resource(
        "maintenance-requests",
        "Maintenance Requests",
        models.MaintenanceRequest,
        (
            Field("resident_id", "Resident ID", "number"),
            Field("category", "Category", required=True),
            Field("description", "Description", "textarea", True),
            Field("priority", "Priority", choices=("low", "medium", "high", "urgent")),
            Field("status", "Status", choices=("open", "assigned", "in progress", "closed")),
        ),
        ("id", "resident_id", "category", "priority", "status", "created_at"),
    ),
    "staff": Resource(
        "staff",
        "Staff",
        models.Staff,
        (
            Field("full_name", "Full Name", required=True),
            Field("phone", "Phone"),
            Field("specialty", "Specialty", required=True),
            Field("availability", "Availability", choices=("available", "busy", "off duty")),
        ),
        ("id", "full_name", "phone", "specialty", "availability"),
    ),
    "assignments": Resource(
        "assignments",
        "Assignments",
        models.Assignment,
        (
            Field("request_id", "Request ID", "number"),
            Field("staff_id", "Staff ID", "number"),
            Field("assigned_date", "Assigned Date", "date"),
            Field("status", "Status", choices=("assigned", "in progress", "completed")),
            Field("notes", "Notes", "textarea"),
        ),
        ("id", "request_id", "staff_id", "assigned_date", "status"),
    ),
    "bills": Resource(
        "bills",
        "Bills",
        models.Bill,
        (
            Field("apartment_id", "Apartment ID", "number"),
            Field("bill_type", "Bill Type", required=True),
            Field("amount", "Amount", "number", True),
            Field("due_date", "Due Date", "date"),
            Field("status", "Status", choices=("unpaid", "paid", "overdue")),
        ),
        ("id", "apartment_id", "bill_type", "amount", "due_date", "status"),
    ),
    "payments": Resource(
        "payments",
        "Payments",
        models.Payment,
        (
            Field("bill_id", "Bill ID", "number"),
            Field("amount", "Amount", "number", True),
            Field("payment_date", "Payment Date", "date"),
            Field("method", "Method", choices=("cash", "card", "upi", "bank transfer")),
            Field("reference_number", "Reference Number"),
        ),
        ("id", "bill_id", "amount", "payment_date", "method", "reference_number"),
    ),
    "notices": Resource(
        "notices",
        "Notices",
        models.Notice,
        (
            Field("title", "Title", required=True),
            Field("message", "Message", "textarea", True),
            Field("posted_by", "Posted By"),
            Field("audience", "Audience", choices=("all residents", "staff", "admins")),
        ),
        ("id", "title", "posted_by", "audience", "posted_at"),
    ),
    "complaints": Resource(
        "complaints",
        "Complaints",
        models.Complaint,
        (
            Field("resident_id", "Resident ID", "number"),
            Field("subject", "Subject", required=True),
            Field("description", "Description", "textarea", True),
            Field("status", "Status", choices=("open", "reviewing", "resolved")),
        ),
        ("id", "resident_id", "subject", "status", "created_at"),
    ),
}


def coerce_value(model: type, field_name: str, value: Any) -> Any:
    column = model.__table__.columns[field_name]
    if value == "":
        return None if column.nullable else ""

    python_type = column.type.python_type
    if python_type is date:
        return date.fromisoformat(value)
    if python_type is datetime:
        return datetime.fromisoformat(value)
    if isinstance(column.type, Integer):
        return int(value)
    if isinstance(column.type, Float):
        return float(value)
    return value
