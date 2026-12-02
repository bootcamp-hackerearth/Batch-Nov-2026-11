
class ModelRegistry:
    def __init__(
        self,
        model_version,
        trained_at,
        auc_test,
        precision_top_decile,
        features,
        file_path
    ):
        self.model_version = model_version
        self.trained_at = trained_at
        self.auc_test = auc_test
        self.precision_top_decile = precision_top_decile
        self.features = features
        self.file_path = file_path
