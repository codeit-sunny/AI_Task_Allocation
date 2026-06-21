import pandas as pd
import random


skills = [
    "Python",
    "SQL",
    "FastAPI",
    "Machine Learning",
    "Java"
]

priorities = [
    "Low",
    "Medium",
    "High"
]


data = []

for i in range(10000):

    employee_skill = random.choice(skills)
    task_skill = random.choice(skills)

    workload = random.randint(0, 10)

    availability = random.choice([0, 1])

    priority = random.choice(priorities)


    # Label creation logic
    if (
        employee_skill == task_skill
        and workload <= 5
        and availability == 1
    ):
        assigned = 1
    else:
        assigned = 0


    data.append([
        employee_skill,
        task_skill,
        workload,
        availability,
        priority,
        assigned
    ])


df = pd.DataFrame(
    data,
    columns=[
        "employee_skill",
        "task_skill",
        "workload",
        "availability",
        "priority",
        "assigned"
    ]
)


df.to_csv(
    "training_data.csv",
    index=False
)


print("Dataset Generated Successfully")
print(df.head())
print("Total Rows:", len(df))