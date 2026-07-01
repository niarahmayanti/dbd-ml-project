import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
from sklearn.metrics import roc_auc_score

# Ganti dengan nama file dataset kamu
df = pd.read_csv("dbd_dataset.csv")

# Target
X = df.drop("hasil", axis=1)
y = df["hasil"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# Random Forest
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Prediksi
y_pred = model.predict(X_test)

# Probabilitas
y_prob = model.predict_proba(X_test)[:, 1]

print("Accuracy :", round(accuracy_score(y_test, y_pred) * 100, 2))
print("Precision:", round(precision_score(y_test, y_pred, pos_label="DBD") * 100, 2))
print("Recall   :", round(recall_score(y_test, y_pred, pos_label="DBD") * 100, 2))
print("F1 Score :", round(f1_score(y_test, y_pred, pos_label="DBD") * 100, 2))
print("ROC AUC  :", round(roc_auc_score((y_test == "DBD").astype(int), y_prob), 2))