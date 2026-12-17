import pandas as pd

def load_eskom(path="data/Eskomdataset.csv"):
    """Load the EskomSePush history and build a continuous hourly stage timeline."""
    df = pd.read_csv(path, parse_dates=["created_at"])
    df = df.sort_values("created_at").reset_index(drop=True)

    # Remove duplicate timestamps (keep the last recorded stage at that time)
    df = df.drop_duplicates(subset="created_at", keep="last").reset_index(drop=True)

    # Forward-fill: each row's stage applies until the next change
    hourly = (
        df.set_index("created_at")
          .resample("h")
          .ffill()["stage"]
          .reset_index()
    )
    hourly.columns = ["timestamp", "stage"]
    return df, hourly

if __name__ == "__main__":
    events, hourly = load_eskom()
    print("Event rows:", len(events))
    print("Hourly rows:", len(hourly))
    print("Date range:", hourly["timestamp"].min(), "to", hourly["timestamp"].max())
    print("\nStage distribution (hourly):")
    print(hourly["stage"].value_counts().sort_index())