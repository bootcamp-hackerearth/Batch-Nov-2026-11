"""Unit tests for Day 10: BaseChurnModel hierarchy, polymorphism, and dunder methods."""

from churn.features.snapshot_feature import SnapshotFeature
from churn.journeys.journey_assignment import CampaignCohort, JourneyAssignment
from churn.models import (
    BaseChurnModel,
    BaselineChurnModel,
    LightGBMChurnClassifier,
)
from practice_day10.employee_inheritance import Developer, Employee, Manager
from practice_day10.playlist_dunders import Playlist


def _sample_snapshots() -> list[SnapshotFeature]:
    rows: list[SnapshotFeature] = []
    for i in range(12):
        churned = 1 if i < 4 else 0
        rows.append(
            SnapshotFeature(
                customer_id=f"CUST-{i:03d}",
                snapshot_date="2026-09-15",
                recency_days=75 if churned else 20,
                frequency_365d=1 if churned else 6,
                monetary_365d=120.0 if churned else 650.0,
                avg_basket_365d=120.0,
                share_discount_orders_90d=0.3,
                email_open_rate_90d=0.05 if churned else 0.70,
                app_sessions_30d=0 if churned else 7,
                loyalty_points_balance=100 if churned else 800,
                label_churn=churned,
            )
        )
    return rows


def test_base_churn_model_inheritance_and_polymorphism() -> None:
    snapshots = _sample_snapshots()
    baseline = BaselineChurnModel(model_version="base-1.0")
    lgbm = LightGBMChurnClassifier(model_version="lgbm-1.0").fit(snapshots)

    models: list[BaseChurnModel] = [baseline, lgbm]
    for model in models:
        assert isinstance(model, BaseChurnModel)
        preds = model.predict(snapshots)
        probs = model.predict_proba(snapshots)
        prec = model.top_decile_precision(snapshots, probs)
        assert len(preds) == len(snapshots)
        assert all(p in (0, 1) for p in preds)
        assert 0.0 <= prec <= 1.0

    assert str(baseline) == "BaselineChurnModel(version=base-1.0)"
    assert repr(baseline) == "BaselineChurnModel(model_version='base-1.0')"
    assert str(lgbm) == "LightGBMChurnClassifier(version=lgbm-1.0)"
    assert repr(lgbm) == "LightGBMChurnClassifier(model_version='lgbm-1.0')"


def test_campaign_cohort_dunders() -> None:
    assignments = [
        JourneyAssignment("camp-10", "c1", "treatment", "SAVE20", "2026-09-01", True),
        JourneyAssignment("camp-10", "c2", "control", None, "2026-09-01", False),
    ]
    cohort = CampaignCohort("camp-10", assignments)

    assert len(cohort) == 2
    assert list(cohort) == assignments
    assert "CampaignCohort(CAMP-10, size=2" in str(cohort)
    assert repr(cohort) == "CampaignCohort(campaign_id='CAMP-10', count=2)"


def test_practice_day10_labs() -> None:
    staff: list[Employee] = [
        Employee("Alex", 50000),
        Developer("Edwin", 80000, "Python"),
        Manager("Kavinaya", 100000, 4),
    ]
    assert [e.calculate_bonus() for e in staff] == [5000.0, 12000.0, 22000.0]

    pl = Playlist("Sprint", ["Track A", "Track B"])
    assert len(pl) == 2
    assert pl[1] == "Track B"
    assert "Track A" in pl
    assert str(pl) == "Playlist 'Sprint' (2 songs)"
