import os
import glob
import kagglehub
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib

path = kagglehub.dataset_download("varshitanalluri/crop-recommendation-dataset")
csv_files = glob.glob(os.path.join(path, "*.csv"))
df = pd.read_csv(csv_files[0])

print("Detected columns:", list(df.columns))

# Use the first 7 columns (N, P, K, Temp, Humidity, pH, Rainfall) as features and the last column as Crop label
X = df.iloc[:, :7].copy()
X.columns = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']
y = df.iloc[:, -1]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)
print(f"Model Accuracy: {accuracy * 100:.2f}%")

joblib.dump(model, "crop_model.pkl")
print("Model saved successfully as crop_model.pkl!")
