
class JourneyAssignment:
    def __init__(
        self,
        campaign_id,
        customer_id,
        group,
        offer_code,
        entered_at,
        retained_90d=None
    ):
        self.campaign_id = campaign_id
        self.customer_id = customer_id
        self.group = group
        self.offer_code = offer_code
        self.entered_at = entered_at
        self.retained_90d = retained_90d
