import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import pickle

# =========================
# LOAD DATASET
# =========================
data = pd.read_csv("kolesterol.csv")

X = data.drop("KolesterolTinggi", axis=1)
y = data["KolesterolTinggi"]

# =========================
# SCALING
# =========================
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# =========================
# TRAIN MODEL (RISK ESTIMATOR)
# =========================
model = LogisticRegression(
    max_iter=1000,
    solver="lbfgs",
    class_weight="balanced"  # penting biar gak bias
)

model.fit(X_scaled, y)

# =========================
# SIMPAN MODEL & SCALER
# =========================
with open("model_kolesterol.pkl", "wb") as f:
    pickle.dump(model, f)

with open("scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

print("✅ Model risiko kolesterol & scaler berhasil disimpan")
