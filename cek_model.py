import joblib

model = joblib.load("model_dbd_baru.pkl")

print(model.feature_names_in_)