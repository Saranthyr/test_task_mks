from uuid import UUID as pyUUID
from datetime import datetime as dt

from sqlalchemy.orm import Mapped, DeclarativeBase, mapped_column, relationship
from sqlalchemy import ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID, VARCHAR, TIMESTAMP, TEXT, INTEGER


class BaseTable(DeclarativeBase):
    pass


class Priority(BaseTable):
    __tablename__ = "priorities"

    id: Mapped[int] = mapped_column(type_=INTEGER, primary_key=True)
    name: Mapped[str] = mapped_column(type_=VARCHAR(64), unique=True)


class Status(BaseTable):
    __tablename__ = "statuses"

    id: Mapped[int] = mapped_column(type_=INTEGER, primary_key=True)
    name: Mapped[str] = mapped_column(type_=VARCHAR(64), unique=True)


class Task(BaseTable):
    __tablename__ = "tasks"

    id: Mapped[pyUUID] = mapped_column(type_=UUID, primary_key=True)

    name: Mapped[str] = mapped_column(type_=VARCHAR(64))
    description: Mapped[str] = mapped_column(type_=TEXT, nullable=True)
    priority_id: Mapped[int] = mapped_column(ForeignKey("priorities.id"))
    status_id: Mapped[int] = mapped_column(ForeignKey("statuses.id"))
    created_at: Mapped[dt] = mapped_column(
        type_=TIMESTAMP, server_default=text("CURRENT_TIMESTAMP")
    )
    started_at: Mapped[dt] = mapped_column(
        type_=TIMESTAMP, nullable=True, server_default=None
    )
    finished_at: Mapped[dt] = mapped_column(
        type_=TIMESTAMP, nullable=True, server_default=None
    )
    result: Mapped[str] = mapped_column(type_=TEXT, nullable=True, server_default=None)
    exceptions: Mapped[str] = mapped_column(
        type_=TEXT, nullable=True, server_default=None
    )

    status: Mapped["Status"] = relationship()
    priority: Mapped["Priority"] = relationship()
