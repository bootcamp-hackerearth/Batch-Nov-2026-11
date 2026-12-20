
from churn import create_app
from churn.data.mysql_loader import load_source_data
from churn.data.snapshot_builder import build_snapshot_dataset
from churn.data.snapshot_persistance import save_snapshot_dataset


app = create_app()

with app.app_context():

    print("\nLoading source data...")

    data = load_source_data()

    print("\nBuilding snapshot dataset...")

    dataset = build_snapshot_dataset(data)

    print("\nSnapshot dataset generated.")
    print("Dataset shape:", dataset.shape)

    print("\nSaving snapshots to MySQL...")

    saved_count = save_snapshot_dataset(dataset)

    print("\n========== SNAPSHOT PERSISTENCE COMPLETE ==========")
    print("Records processed:", saved_count)
    print("===================================================")
