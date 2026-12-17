import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score

def build_daily_features(hourly):
    """Aggregate hourly stage data to daily features."""
    hourly = hourly.copy()
    hourly["date"] = hourly["timestamp"].dt.date
    daily = hourly.groupby("date").agg(
        max_stage=("stage", "max"),
        mean_stage=("stage", "mean"),
        any_outage=("stage", lambda s: int((s > 0).any())),
    ).reset_index()
    daily["date"] = pd.to_datetime(daily["date"])
    daily = daily.sort_values("date").reset_index(drop=True)

    # Lag features: previous 1, 2, 7 days
    for lag in [1, 2, 7]:
        daily[f"max_stage_lag{lag}"] = daily["max_stage"].shift(lag)
        daily[f"any_outage_lag{lag}"] = daily["any_outage"].shift(lag)

    # Rolling 7-day average of max stage (shifted to avoid leakage)
    daily["rolling7_max"] = daily["max_stage"].shift(1).rolling(7).mean()

    # Target: will there be any load-shedding tomorrow?
    daily["target"] = daily["any_outage"].shift(-1)

    return daily.dropna().reset_index(drop=True)

def train_model(daily):
    features = [
        "max_stage", "mean_stage", "any_outage",
        "max_stage_lag1", "max_stage_lag2", "max_stage_lag7",
        "any_outage_lag1", "any_outage_lag2", "any_outage_lag7",
        "rolling7_max",
    ]
    X = daily[features]
    y = daily["target"].astype(int)

    split = int(len(daily) * 0.8)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]

    model = RandomForestClassifier(n_estimators=200, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:, 1]
    acc = accuracy_score(y_test, preds)
    auc = roc_auc_score(y_test, probs) if len(set(y_test)) > 1 else float("nan")

    return model, features, acc, auc, X_test, y_test

if __name__ == "__main__":
    from load_data import load_eskom
    _, hourly = load_eskom()
    daily = build_daily_features(hourly)
    print("Daily rows:", len(daily))
    print("Target balance:", daily["target"].value_counts().to_dict())

    model, features, acc, auc, X_test, y_test = train_model(daily)
    print(f"Accuracy: {acc:.3f}")
    print(f"AUC: {auc:.3f}")
    print("\nFeature importance:")
    imp = pd.Series(model.feature_importances_, index=features).sort_values(ascending=False)
    print(imp)