from sqlalchemy import BigInteger, Column, Integer
from sqlalchemy.dialects.mysql import insert

from .base import Base, SessionLocal


class FeedRevision(Base):
    __tablename__ = 'feed_revision'
    Id = Column(Integer, primary_key=True, autoincrement=False)
    Version = Column(BigInteger, nullable=False)


def bump_feed_revision(session):
    # Commit the revision with the write. Redis can safely reuse its old data after an outage.
    statement = insert(FeedRevision).values(Id=1, Version=1)
    session.execute(statement.on_duplicate_key_update(Version=FeedRevision.Version + 1))


def get_feed_revision():
    with SessionLocal() as session:
        entry = session.get(FeedRevision, 1)
        return entry.Version if entry else 0
