from sqlalchemy import Column, Integer, String, Date
from .db import Base

class Claim(Base):
    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)
    member_name = Column(String)
    drug_name = Column(String)
    claim_date = Column(Date)
    status = Column(String)
