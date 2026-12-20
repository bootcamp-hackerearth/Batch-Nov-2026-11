from app import create_app
from app.routes.campaigns import check_offer_cost_guardrail

app = create_app()