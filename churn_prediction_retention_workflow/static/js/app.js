
// Shared JavaScript for the Customer Churn Prediction dashboard

document.addEventListener("DOMContentLoaded", () => {

    console.log("Customer Churn Prediction dashboard loaded.");

    // ==========================================
    // TRAINING FORM FUNCTIONALITY
    // ==========================================

    const trainingForm = document.getElementById("trainingForm");

    if (trainingForm) {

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

    }

    // ==========================================
    // CAMPAIGNS FORM FUNCTIONALITY - DAY 31
    // ==========================================

    const campaignForm = document.getElementById("campaignForm");

    if (campaignForm) {

        const submitButton = document.getElementById("submitCampaign");
        const resultBox = document.getElementById("campaignResult");

        campaignForm.addEventListener("submit", async (event) => {

            event.preventDefault();

            if (!campaignForm.checkValidity()) {
                campaignForm.reportValidity();
                return;
            }

            const selectedBands = Array.from(
                campaignForm.querySelectorAll(
                    'input[name="bands"]:checked'
                )
            ).map(checkbox => checkbox.value);

            if (selectedBands.length === 0) {
                resultBox.className = "mt-4 alert alert-danger";
                resultBox.textContent =
                    "Please select at least one customer value band.";
                return;
            }

            const payload = {
                campaign_id: document.getElementById("campaignId").value.trim(),
                entered_at: document.getElementById("enteredAt").value,
                control_pct: Number(document.getElementById("controlPct").value),
                min_probability: Number(document.getElementById("minProbability").value),
                bands: selectedBands,
                seed: Number(document.getElementById("seed").value)
            };

            submitButton.disabled = true;
            submitButton.textContent = "Creating Campaign...";

            resultBox.className = "mt-4 alert alert-info";
            resultBox.textContent = "Submitting campaign request...";

            try {

                const response = await fetch("/api/v1/campaigns", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(payload)
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.error || "Unable to create campaign."
                    );
                }

                resultBox.className = "mt-4 alert alert-success";
                resultBox.textContent =
                    `Campaign created successfully! Eligible: ${data.eligible}, Treatment: ${data.treatment}, Control: ${data.control}`;

            } catch (error) {

                resultBox.className = "mt-4 alert alert-danger";
                resultBox.textContent = error.message;

            } finally {

                submitButton.disabled = false;
                submitButton.textContent = "Create Campaign";

            }

        });

    }

    // ==========================================
    // MODELS PAGE FUNCTIONALITY - DAY 29
    // ==========================================

    const modelsTableBody = document.getElementById("modelsTableBody");

    // Run only on the Models page
    if (modelsTableBody) {

        const modelsMessage = document.getElementById("modelsMessage");

        // Load latest model metrics
        async function loadLatestModelMetrics() {

            modelsMessage.className = "mt-3 alert alert-info";
            modelsMessage.textContent = "Loading latest model metrics...";

            try {

                const response = await fetch(
                    "/api/v1/models/latest/metrics"
                );

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.error || "Unable to load model metrics."
                    );
                }

                modelsTableBody.innerHTML = `
                    <tr>
                        <td>AUC Test</td>
                        <td>${data.auc_test}</td>
                    </tr>
                    <tr>
                        <td>Baseline Precision (Top Decile)</td>
                        <td>${data.baseline_precision_top_decile}</td>
                    </tr>
                    <tr>
                        <td>Model Precision (Top Decile)</td>
                        <td>${data.precision_top_decile}</td>
                    </tr>
                `;

                modelsMessage.className = "mt-3 alert alert-success";
                modelsMessage.textContent =
                    "Model metrics loaded successfully.";

            } catch (error) {

                modelsMessage.className = "mt-3 alert alert-danger";
                modelsMessage.textContent = error.message;

            }

        }

        loadLatestModelMetrics();

    }

});
