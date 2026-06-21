import pandas as pd

from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

from xgboost import XGBClassifier
import joblib


# Load dataset
df = pd.read_csv("training_data.csv")


# Encoders
skill_encoder = LabelEncoder()
priority_encoder = LabelEncoder()


# Combine skill values for same encoding
all_skills = pd.concat([
    df["employee_skill"],
    df["task_skill"]
])

skill_encoder.fit(all_skills)


df["employee_skill"] = skill_encoder.transform(
    df["employee_skill"]
)

df["task_skill"] = skill_encoder.transform(
    df["task_skill"]
)


df["priority"] = priority_encoder.fit_transform(
    df["priority"]
)


# Features
X = df[
    [
        "employee_skill",
        "task_skill",
        "workload",
        "availability",
        "priority"
    ]
]


# Target
y = df["assigned"]


# Train test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)


# Model
model = XGBClassifier(
    n_estimators=100,
    max_depth=5,
    learning_rate=0.1,
    random_state=42
)


# Training
model.fit(
    X_train,
    y_train
)


# Evaluation
prediction = model.predict(X_test)

accuracy = accuracy_score(
    y_test,
    prediction
)

print("Accuracy:", accuracy)

print(
    classification_report(
        y_test,
        prediction
    )
)


# Save model
joblib.dump(
    model,
    "task_allocator.pkl"
)


# Save encoders
joblib.dump(
    skill_encoder,
    "skill_encoder.pkl"
)

joblib.dump(
    priority_encoder,
    "priority_encoder.pkl"
)


print("Model Saved Successfully!")