from sqlalchemy import Column, DateTime, Index, Integer, String
from sqlalchemy.dialects.mysql import MEDIUMBLOB, VARBINARY
from sqlalchemy.orm import deferred

from .base import Base


class SiteSettings(Base):
    __tablename__ = 'site_settings'
    Id = Column(Integer, primary_key=True)
    Filing = Column(String(80), nullable=False)
    HomeTitle = Column(String(80))
    BrowserTitle = Column(String(80))
    Favicon = deferred(Column(MEDIUMBLOB))
    FaviconHash = Column(String(64))
    SMTPUsername = Column(String(254))
    SMTPHost = Column(String(253))
    SMTPPort = Column(Integer)
    SMTPSecurity = Column(String(8))
    SMTPSecret = deferred(Column(VARBINARY(2048)))
    SMTPTestAt = Column(DateTime)


class HostedImage(Base):
    __tablename__ = 'hosted_image'
    Id = Column(String(32), primary_key=True)
    Mime = Column(String(24), nullable=False)
    Content = Column(MEDIUMBLOB, nullable=False)
    ExpiresAt = Column(DateTime, index=True)
    OwnerUUID = Column(String(36))
    UploadedAt = Column(DateTime)
    __table_args__ = (Index('ix_hosted_image_owner_uploaded', 'OwnerUUID', 'UploadedAt', 'Id'),)
