
from database.connection import engine, Base

from database.snapshot_feature_model import SnapshotFeatureModel
from database.score_model import ScoreModel
from database.journey_assignment_model import JourneyAssignmentModel
from database.model_registry_model import ModelRegistryModel

Base.metadata.create_all(bind=engine)

print("All database tables created successfully!")
