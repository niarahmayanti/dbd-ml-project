import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
from sklearn.metrics import roc_auc_score
from sklearn.metrics import confusion_matrix
from sklearn.metrics import classification_report

import joblib

# =========================
# LOAD DATASET
# =========================

data = pd.read_csv('dbd_dataset_baru.csv')

# =========================
# CEK DATASET
# =========================

print("===== DATASET =====")
print(data.head())

print("\nJumlah Data :", len(data))

print("\nNama Kolom :")
print(data.columns)

# =========================
# FITUR & TARGET
# =========================

X = data.drop('hasil', axis=1)

y = data['hasil']

# =========================
# CEK FITUR
# =========================

print("\n===== FITUR =====")
print(X.columns)

print("\nJumlah fitur :", X.shape[1])

# =========================
# SPLIT DATA
# =========================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.3,
    random_state=42,
    stratify=y
)

print("\nJumlah Data Training :", len(X_train))
print("Jumlah Data Testing  :", len(X_test))

# =========================
# MODEL RANDOM FOREST
# =========================

model = RandomForestClassifier(
    n_estimators=150,
    max_depth=6,
    min_samples_split=3,
    min_samples_leaf=1,
    max_features='sqrt',
    bootstrap=True,
    random_state=42
)

# =========================
# TRAINING MODEL
# =========================

model.fit(X_train, y_train)

# =========================
# PREDIKSI
# =========================

y_pred = model.predict(X_test)

# =========================
# PROBABILITAS ROC-AUC
# =========================

y_prob = model.predict_proba(X_test)

# Ambil index kelas DBD
dbd_index = list(model.classes_).index('DBD')

# Probabilitas kelas DBD
y_prob_dbd = y_prob[:, dbd_index]

# =========================
# HITUNG METRIK
# =========================

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test,
    y_pred,
    pos_label='DBD'
)

recall = recall_score(
    y_test,
    y_pred,
    pos_label='DBD'
)

f1 = f1_score(
    y_test,
    y_pred,
    pos_label='DBD'
)

# Ubah label jadi biner
y_test_binary = [1 if i == 'DBD' else 0 for i in y_test]

# ROC AUC
roc = roc_auc_score(
    y_test_binary,
    y_prob_dbd
)

# =========================
# CONFUSION MATRIX
# =========================

cm = confusion_matrix(y_test, y_pred)

print("\n===== CONFUSION MATRIX =====")
print(cm)

# =========================
# CLASSIFICATION REPORT
# =========================

print("\n===== CLASSIFICATION REPORT =====")
print(classification_report(y_test, y_pred))

# =========================
# TAMPILKAN HASIL
# =========================

print("\n===== PERFORMA MODEL =====")

print("Accuracy  :", round(accuracy * 100, 2), "%")

print("Precision :", round(precision * 100, 2), "%")

print("Recall    :", round(recall * 100, 2), "%")

print("F1-Score  :", round(f1 * 100, 2), "%")

print("ROC-AUC   :", round(roc, 2))

# =========================
# FEATURE IMPORTANCE
# =========================

importance = model.feature_importances_

fitur = pd.DataFrame({
    'Fitur': X.columns,
    'Importance': importance
})

fitur = fitur.sort_values(
    by='Importance',
    ascending=False
)

print("\n===== FEATURE IMPORTANCE =====")
print(fitur)

# =========================
# SIMPAN MODEL
# =========================

joblib.dump(model, 'model_dbd_baru.pkl')

print("\nModel berhasil dibuat!")
print("File model : model_dbd_baru.pkl")