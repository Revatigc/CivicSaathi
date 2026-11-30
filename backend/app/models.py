from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class Report(Base):
    __tablename__ = "reports"
    id: Mapped[str] = mapped_column(String(24), primary_key=True)
    category: Mapped[str] = mapped_column(String(100), index=True)
    description: Mapped[str] = mapped_column(Text)
    location: Mapped[str] = mapped_column(String(300))
    language: Mapped[str] = mapped_column(String(30), default="English")
    status: Mapped[str] = mapped_column(String(40), default="Submitted", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    events: Mapped[list["ReportEvent"]] = relationship(back_populates="report", cascade="all, delete-orphan")

class ReportEvent(Base):
    __tablename__ = "report_events"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    report_id: Mapped[str] = mapped_column(ForeignKey("reports.id"))
    status: Mapped[str] = mapped_column(String(40))
    note: Mapped[str] = mapped_column(String(250), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    report: Mapped[Report] = relationship(back_populates="events")
