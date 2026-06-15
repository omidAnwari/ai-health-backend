import pandas as pd
import joblib
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


# خواندن dataset
data = pd.read_csv("diagnosis/ml/dataset.csv")

# جدا کردن features و label
X = data.drop("disease", axis=1)
y = data["disease"]

# تقسیم داده به train و test
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# ساخت مدل Decision Tree
model = DecisionTreeClassifier(random_state=42)

# آموزش مدل
model.fit(X_train, y_train)

# تست مدل
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print("Model Accuracy:", accuracy)

# ذخیره مدل
joblib.dump(model, "diagnosis/ml/disease_model.pkl")

print("Model saved successfully.")