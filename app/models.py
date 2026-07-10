from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    phone: Mapped[str] = mapped_column(String(20), default="")
    role: Mapped[str] = mapped_column(String(30), default="resident")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    resident: Mapped["Resident | None"] = relationship(back_populates="user")


class Apartment(Base):
    __tablename__ = "apartments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    unit_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    floor: Mapped[int] = mapped_column(Integer, nullable=False)
    bedrooms: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(30), default="occupied")

    residents: Mapped[list["Resident"]] = relationship(back_populates="apartment")
    bills: Mapped[list["Bill"]] = relationship(back_populates="apartment")


class Resident(Base):
    __tablename__ = "residents"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    apartment_id: Mapped[int | None] = mapped_column(ForeignKey("apartments.id"))
    move_in_date: Mapped[date | None] = mapped_column(Date)
    emergency_contact: Mapped[str] = mapped_column(String(120), default="")

    user: Mapped["User | None"] = relationship(back_populates="resident")
    apartment: Mapped["Apartment | None"] = relationship(back_populates="residents")
    requests: Mapped[list["MaintenanceRequest"]] = relationship(back_populates="resident")
    complaints: Mapped[list["Complaint"]] = relationship(back_populates="resident")


class Staff(Base):
    __tablename__ = "staff"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), default="")
    specialty: Mapped[str] = mapped_column(String(80), nullable=False)
    availability: Mapped[str] = mapped_column(String(30), default="available")

    assignments: Mapped[list["Assignment"]] = relationship(back_populates="staff")


class MaintenanceRequest(Base):
    __tablename__ = "maintenance_requests"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    resident_id: Mapped[int | None] = mapped_column(ForeignKey("residents.id"))
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="medium")
    status: Mapped[str] = mapped_column(String(30), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    resident: Mapped["Resident | None"] = relationship(back_populates="requests")
    assignments: Mapped[list["Assignment"]] = relationship(back_populates="request")


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    request_id: Mapped[int | None] = mapped_column(ForeignKey("maintenance_requests.id"))
    staff_id: Mapped[int | None] = mapped_column(ForeignKey("staff.id"))
    assigned_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(30), default="assigned")
    notes: Mapped[str] = mapped_column(Text, default="")

    request: Mapped["MaintenanceRequest | None"] = relationship(back_populates="assignments")
    staff: Mapped["Staff | None"] = relationship(back_populates="assignments")


class Bill(Base):
    __tablename__ = "bills"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    apartment_id: Mapped[int | None] = mapped_column(ForeignKey("apartments.id"))
    bill_type: Mapped[str] = mapped_column(String(50), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(30), default="unpaid")

    apartment: Mapped["Apartment | None"] = relationship(back_populates="bills")
    payments: Mapped[list["Payment"]] = relationship(back_populates="bill")


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    bill_id: Mapped[int | None] = mapped_column(ForeignKey("bills.id"))
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    payment_date: Mapped[date | None] = mapped_column(Date)
    method: Mapped[str] = mapped_column(String(40), default="cash")
    reference_number: Mapped[str] = mapped_column(String(80), default="")

    bill: Mapped["Bill | None"] = relationship(back_populates="payments")


class Notice(Base):
    __tablename__ = "notices"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    posted_by: Mapped[str] = mapped_column(String(100), default="Admin")
    posted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    audience: Mapped[str] = mapped_column(String(50), default="all residents")


class Complaint(Base):
    __tablename__ = "complaints"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    resident_id: Mapped[int | None] = mapped_column(ForeignKey("residents.id"))
    subject: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="open")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    resident: Mapped["Resident | None"] = relationship(back_populates="complaints")
