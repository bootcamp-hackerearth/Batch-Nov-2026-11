import pandas as pd
from features.features import prepare_features
from features.label import create_churn_labels
from models.baseline import predict_baseline
from scoring.score import calculate_risk_score
from scoring.reasons import generate_risk_reasons
from journeys.eligibility import check_journey_eligibility
from journeys.assign import assign_customer_groups
from reporting.uplift import calculate_uplift
from reporting.guardrail import check_offer_guardrail

def run_churn_workflow():
    # 1. Load customer data
    data = pd.read_csv("data/customer_data.csv")

    # 2. Prepare features and create churn labels
    data = prepare_features(data)
    data = create_churn_labels(data)

    # 3. Identify active customers
    data["is_active"] = data["frequency_365d"] >= 1

    # 4. Identify at-risk customers
    data = predict_baseline(data)
    data = calculate_risk_score(data)
    data = generate_risk_reasons(data)

    # 5. Display customer risk reasons
    print("\nCUSTOMER RISK REASONS")
    print("---------------------")
    print(
        data[
            ["customer_id", "risk_score", "risk_reasons"]
        ].to_string(index=False)
    )

    # 6. Check retention journey eligibility
    data = check_journey_eligibility(data)
    # 7. Assign treatment and control groups
    data = assign_customer_groups(data)

    # 8. Add simulated demo outcomes and offer costs
    data["simulated_retained_90d"] = (
        data["recency_days"] <= 90
    ).astype(int)

    data["retained_90d"] = data["simulated_retained_90d"]
    data["offer_cost"] = 100.0

    # 9. Calculate retention uplift
    uplift_results = calculate_uplift(data)

    # 10. Check offer cost guardrail
    data = check_offer_guardrail(data)

    # 11. Display customer summary
    print("\nCUSTOMER CHURN SUMMARY")
    print("----------------------")
    print("Active customers:", data["is_active"].sum())
    print("Total records:", len(data))
    print("High-risk customers:", data["baseline_prediction"].sum())
    print("Journey eligible:", data["journey_eligible"].sum())

    print("\nGROUP DISTRIBUTION")
    print("------------------")
    print(data["group"].value_counts())

    # 12. Display retention report
    print("\nRETENTION REPORT")
    print("----------------")
    print("Treatment retention:", uplift_results["treatment_retention"])
    print("Control retention:", uplift_results["control_retention"])
    print("Uplift:", uplift_results["uplift"])
    print(
        "95% CI:",
        uplift_results["ci_low"],
        "to",
        uplift_results["ci_high"]
    )

    # 13. Display offer cost report
    print("\nOFFER COST REPORT")
    print("-----------------")
    print("Approved offers:", data["offer_approved"].sum())
    print("Rejected offers:", (~data["offer_approved"]).sum())

    # 14. Save results
    data.to_csv("data/scored_customers.csv", index=False)
    print("\nResults saved to data/scored_customers.csv")

    return data, uplift_results


def view_customer_summary(data):
    print("\nCUSTOMER SUMMARY")
    print("----------------")
    print("Total records:", len(data))
    print("Active customers:", data["is_active"].sum())
    print("High-risk customers:", data["baseline_prediction"].sum())
    print("Journey eligible:", data["journey_eligible"].sum())

    print("\nCustomer groups:")
    print(data["group"].value_counts())


def view_risk_analysis(data):
    print("\nRISK ANALYSIS")
    print("-------------")

    columns = [
        "customer_id",
        "risk_score",
        "baseline_prediction",
        "risk_reasons",
    ]

    print(data[columns].to_string(index=False))


def view_retention_report(uplift):
    print("\nRETENTION REPORT")
    print("----------------")
    print("Treatment retention:", uplift["treatment_retention"])
    print("Control retention:", uplift["control_retention"])
    print("Uplift:", uplift["uplift"])
    print(
        "95% Confidence Interval:",
        uplift["ci_low"],
        "to",
        uplift["ci_high"]
    )


def view_offer_guardrail_report(data):
    print("\nOFFER GUARDRAIL REPORT")
    print("---------------------")
    print("Total offers:", len(data))
    print("Approved offers:", data["offer_approved"].sum())
    print("Rejected offers:", (~data["offer_approved"]).sum())

    columns = [
        "customer_id",
        "offer_cost",
        "max_allowed_offer_cost",
        "offer_approved",
    ]

    print("\nOffer details:")
    print(data[columns].to_string(index=False))


def main():
    data = None
    uplift_results = None

    while True:
        print("\n====================================")
        print("   CHURN PREDICTION SYSTEM")
        print("====================================")
        print("1. Run Complete Churn Workflow")
        print("2. View Customer Summary")
        print("3. View Risk Analysis")
        print("4. View Retention Report")
        print("5. View Offer Guardrail Report")
        print("6. Exit")
        print("====================================")

        choice = input("Enter your choice (1-6): ").strip()

        if choice == "1":
            try:
                workflow_data, workflow_uplift = run_churn_workflow()
                data = workflow_data
                uplift_results = workflow_uplift

            except Exception as error:
                print("\nWorkflow failed:", error)

        elif choice in ["2", "3", "4", "5"]:
            if data is None:
                print("\nPlease run the complete workflow first.")
                continue

            if choice == "2":
                view_customer_summary(data)

            elif choice == "3":
                view_risk_analysis(data)

            elif choice == "4":
                view_retention_report(uplift_results)

            elif choice == "5":
                view_offer_guardrail_report(data)

        elif choice == "6":
            print("\nThank you for using the Churn Prediction System!")
            break

        else:
            print("\nInvalid choice! Please enter a number between 1 and 6.")


if __name__ == "__main__":
    main()
