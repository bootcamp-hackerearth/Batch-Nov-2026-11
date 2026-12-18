from churn import create_app
from churn.extensions import db

# Import all models so SQLAlchemy knows about their tables
from churn.models.snapshot_feature import SnapshotFeatureModel
from churn.models.score import ScoreModel
from churn.models.journey_assignment import JourneyAssignmentModel
from churn.models.model_registry import ModelRegistryModel
from churn.models.training_run import (
    TrainingRunModel,
    TrainingRunGuardModel
)
from churn.models.customer_profile import CustomerProfileModel


app = create_app()


if __name__ == "__main__":

    with app.app_context():

        db.create_all()

        # Create the single guard row if it doesn't exist
        guard = db.session.get(TrainingRunGuardModel, 1)

        if guard is None:
            db.session.add(
                TrainingRunGuardModel(id=1)
            )
            db.session.commit()

        print("Database tables created successfully!")