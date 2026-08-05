from sqlalchemy import Column, Integer, String, DateTime
from database.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    fullname = Column(String, unique=True, nullable=False)

    email = Column(String, unique=True, nullable=False)

    
    password = Column(String, nullable=False)

    
    otp = Column(String, nullable=True)

    
    otp_expiry = Column(DateTime, nullable=True)
    profile_image = Column(String, nullable=True)