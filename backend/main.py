import joblib
import pandas as pd
import os
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from database import engine, SessionLocal
from models import Base, Employee, Task, Assignment
from schemas import EmployeeCreate, TaskCreate


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================
# Load ML Model
# ==========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


model = joblib.load(
    os.path.join(BASE_DIR, "task_allocator.pkl")
)

skill_encoder = joblib.load(
    os.path.join(BASE_DIR, "skill_encoder.pkl")
)

priority_encoder = joblib.load(
    os.path.join(BASE_DIR, "priority_encoder.pkl")
)


# Create Tables
Base.metadata.create_all(bind=engine)


# Database Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@app.get("/")
def home():
    return {
        "message": "AI Task Allocation System Running"
    }



# ==========================
# Employee APIs
# ==========================

@app.post("/employees")
def add_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db)
):

    new_employee = Employee(
        employee_name=employee.employee_name,
        skills=employee.skills,
        workload=employee.workload,
        availability=employee.availability
    )

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return {
        "message": "Employee Added Successfully",
        "employee_id": new_employee.employee_id
    }



@app.get("/employees")
def get_employees(
    db: Session = Depends(get_db)
):

    return db.query(Employee).all()



# ==========================
# Task APIs
# ==========================

@app.post("/tasks")
def add_task(
    task: TaskCreate,
    db: Session = Depends(get_db)
):

    new_task = Task(
        task_name=task.task_name,
        required_skill=task.required_skill,
        priority=task.priority,
        deadline=task.deadline,
        status=task.status
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return {
        "message": "Task Added Successfully",
        "task_id": new_task.task_id
    }



@app.get("/tasks")
def get_tasks(
    db: Session = Depends(get_db)
):

    return db.query(Task).all()



# ==========================
# Normal Allocation
# ==========================

@app.post("/allocate-task/{task_id}")
def allocate_task(
    task_id: int,
    db: Session = Depends(get_db)
):

    task = db.query(Task).filter(
        Task.task_id == task_id
    ).first()


    if not task:
        return {
            "error": "Task not found"
        }


    existing = db.query(Assignment).filter(
        Assignment.task_id == task_id
    ).first()


    if existing:
        return {
            "message": "Task already assigned"
        }



    employees = db.query(Employee).filter(
        Employee.availability == True
    ).all()


    best_employee = None
    min_workload = 999999



    for emp in employees:

        if task.required_skill.lower() in emp.skills.lower():

            if emp.workload < min_workload:

                min_workload = emp.workload
                best_employee = emp



    if not best_employee:
        return {
            "message": "No suitable employee found"
        }



    assignment = Assignment(
        employee_id=best_employee.employee_id,
        task_id=task.task_id
    )


    db.add(assignment)

    task.status = "Assigned"

    best_employee.workload += 1


    db.commit()
    db.refresh(task)


    return {

        "task": task.task_name,
        "assigned_to": best_employee.employee_name

    }



# ==========================
# ML XGBoost Allocation
# ==========================

@app.post("/ml-allocate-task/{task_id}")
def ml_allocate_task(
    task_id: int,
    db: Session = Depends(get_db)
):


    task = db.query(Task).filter(
        Task.task_id == task_id
    ).first()



    if not task:

        return {
            "error": "Task not found"
        }



    existing_assignment = db.query(Assignment).filter(
        Assignment.task_id == task_id
    ).first()



    if existing_assignment:

        return {
            "message": "Task already assigned"
        }




    employees = db.query(Employee).filter(
        Employee.availability == True
    ).all()



    best_employee = None
    best_score = -1




    for emp in employees:


        try:


            employee_skill = skill_encoder.transform(
                [emp.skills]
            )[0]


            task_skill = skill_encoder.transform(
                [task.required_skill]
            )[0]


            priority = priority_encoder.transform(
                [task.priority]
            )[0]



            data = pd.DataFrame(

                [[
                    employee_skill,
                    task_skill,
                    emp.workload,
                    emp.availability,
                    priority
                ]],

                columns=[
                    "employee_skill",
                    "task_skill",
                    "workload",
                    "availability",
                    "priority"
                ]

            )



            prediction = model.predict_proba(data)[0][1]



            if prediction > best_score:

                best_score = prediction
                best_employee = emp



        except Exception as e:

            print(e)




    if not best_employee:

        return {
            "message": "No suitable employee found"
        }




    assignment = Assignment(

        employee_id=best_employee.employee_id,

        task_id=task.task_id

    )



    db.add(assignment)



    # Update Status

    task.status = "Assigned"



    # Update workload

    best_employee.workload += 1



    db.commit()

    db.refresh(task)



    return {


        "task": task.task_name,

        "assigned_to": best_employee.employee_name,

        "confidence": float(best_score)


    }

@app.get("/dashboard-stats")
def dashboard_stats(db: Session = Depends(get_db)):

    total_employees = db.query(Employee).count()

    total_tasks = db.query(Task).count()

    assigned_tasks = db.query(Task).filter(
        Task.status == "Assigned"
    ).count()

    pending_tasks = db.query(Task).filter(
        Task.status == "Pending"
    ).count()

    return {
        "total_employees": total_employees,
        "total_tasks": total_tasks,
        "assigned_tasks": assigned_tasks,
        "pending_tasks": pending_tasks
    }