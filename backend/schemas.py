from pydantic import BaseModel

class EmployeeCreate(BaseModel):
    employee_name: str
    skills: str
    workload: int
    availability: bool

class TaskCreate(BaseModel):
    task_name: str
    required_skill: str
    priority: str
    deadline: str
    status: str