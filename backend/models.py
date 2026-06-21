from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Employee(Base):
    __tablename__ = "employees"

    employee_id = Column(Integer, primary_key=True, index=True)
    employee_name = Column(String(100))
    skills = Column(String(255))
    workload = Column(Integer)
    availability = Column(Boolean, default=True)

class Task(Base):
    __tablename__ = "tasks"

    task_id = Column(Integer, primary_key=True, index=True)
    task_name = Column(String(100))
    required_skill = Column(String(100))
    priority = Column(String(20))
    deadline = Column(String(50))
    status = Column(String, default="Pending")

class Assignment(Base):
    __tablename__ = "assignments"

    assignment_id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer)
    task_id = Column(Integer)