import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib

# LOAD DATASET
data = pd.read_csv('dbd_dataset_besar.csv')

# FITUR
X = data.drop('hasil', axis=1)

# TARGET
y = data['hasil']

# SPLIT
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# MODEL
model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

# TRAINING
model.fit(X_train, y_train)

# SIMPAN MODEL
joblib.dump(model, 'model_dbd_baru.pkl')

print("Model berhasil dibuat!")