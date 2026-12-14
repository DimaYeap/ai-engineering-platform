# Reviewed excerpt from the deployed Agent Control Center.
# Code is unchanged. Angle-bracket values replace real host addresses,
# private paths and Home Assistant entity identifiers, and must be supplied
# per installation. An excerpt for review, not a deployable service.
import time
import uuid
from pathlib import Path
from sqlalchemy import create_engine, String, Text, Float, Integer, JSON, event, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Meta(Base):
    __tablename__ = 'metadata'
    key: Mapped[str] = mapped_column(String, primary_key=True)
    value: Mapped[str] = mapped_column(String)


class Task(Base):
    __tablename__ = 'tasks'
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default='')
    agent_id: Mapped[str] = mapped_column(String, index=True)
    parent_id: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default='QUEUED')
    priority: Mapped[str] = mapped_column(String, default='NORMAL')
    created_at: Mapped[float] = mapped_column(Float, default=time.time)
    started_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    ended_at: Mapped[float | None] = mapped_column(Float, nullable=True)
    progress: Mapped[int | None] = mapped_column(Integer, nullable=True)
    result: Mapped[str | None] = mapped_column(Text, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    trace: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class Activity(Base):
    __tablename__ = 'activity'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    at: Mapped[float] = mapped_column(Float, default=time.time)
    agent_id: Mapped[str] = mapped_column(String)
    target: Mapped[str | None] = mapped_column(String, nullable=True)
    message: Mapped[str] = mapped_column(Text)
    level: Mapped[str] = mapped_column(String, default='INFO')


class Audit(Base):
    __tablename__ = 'audit'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    at: Mapped[float] = mapped_column(Float, default=time.time)
    source: Mapped[str] = mapped_column(String)
    method: Mapped[str] = mapped_column(String)
    path: Mapped[str] = mapped_column(String)
    outcome: Mapped[str] = mapped_column(String)
    status: Mapped[int] = mapped_column(Integer)
    detail: Mapped[str] = mapped_column(String, default='')


def create_db(url: str, mode: str):
    kwargs = {}
    if url.startswith('sqlite'):
        path = url.removeprefix('sqlite:///')
        if path != ':memory:':
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        kwargs['connect_args'] = {'check_same_thread': False}
        if ':memory:' in url:
            kwargs['poolclass'] = StaticPool
    engine = create_engine(url, **kwargs)
    if url.startswith('sqlite'):
        @event.listens_for(engine, 'connect')
        def configure_sqlite(conn, _):
            conn.execute('PRAGMA journal_mode=WAL')
            conn.execute('PRAGMA busy_timeout=5000')
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory.begin() as db:
        existing = db.get(Meta, 'mode')
        if existing and existing.value != mode:
            raise ValueError('Demo/live database mismatch. Use a separate database.')
        if not existing:
            db.add(Meta(key='mode', value=mode))
    return factory


def serialize(row):
    data = {c.name: getattr(row, c.name) for c in row.__table__.columns}
    if isinstance(row, Task):
        data['duration_seconds'] = max(0, (row.ended_at or time.time()) - row.started_at) if row.started_at else None
    return data


def record(db, agent_id, message, target=None, level='INFO'):
    db.add(Activity(agent_id=agent_id, message=message, target=target, level=level))
    db.flush()
    cutoff = db.scalar(select(Activity.id).order_by(Activity.id.desc()).offset(1999).limit(1))
    if cutoff:
        from sqlalchemy import delete
        db.execute(delete(Activity).where(Activity.id < cutoff))
