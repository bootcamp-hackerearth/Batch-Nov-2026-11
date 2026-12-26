
// Shared JavaScript for the Customer Churn Prediction dashboard

document.addEventListener("DOMContentLoaded", () => {

    console.log("Customer Churn Prediction dashboard loaded.");

    const trainingForm = document.getElementById("trainingForm");

    if (!trainingForm) {
        return;
    }

    const submitButton = document.getElementById("submitTraining");
    const resultBox = document.getElementById("trainingResult");

    trainingForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        if (!trainingForm.checkValidity()) {
            trainingForm.reportValidity();
            return;
        }

        const payload = {
            train_end: document.getElementById("trainEnd").value,
            valid_months: Number(document.getElementById("validMonths").value),
            test_months: Number(document.getElementById("testMonths").value)
        };

        submitButton.disabled = true;
        submitButton.textContent = "Starting Training...";

        resultBox.className = "mt-4 alert alert-info";
        resultBox.textContent = "Submitting training request...";

        try {

            const response = await fetch("/api/v1/training-runs", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "Unable to start training."
                );
            }

            resultBox.className = "mt-4 alert alert-success";
            resultBox.textContent =
                `Training started successfully! Run ID: ${data.run_id}`;

        } catch (error) {

            resultBox.className = "mt-4 alert alert-danger";
            resultBox.textContent = error.message;

        } finally {

            submitButton.disabled = false;
            submitButton.textContent = "Start Training";

        }

    });

});
