
/* ========================================
   1. INITIALIZE SOIL SCAN PAGE
======================================== */

requireAuth().then(() => {
    const image = el("image");
    const preview = el("preview");
    const button = el("scan-btn");

    // ========================================
    // 2. IMAGE SELECTION AND PREVIEW
    // ========================================

    image.addEventListener("change", () => {
        const file = image.files?.[0];

        // Clear preview if no file is selected
        if (!file) {
            preview.removeAttribute("src");
            preview.classList.add("hidden");
            return;
        }

        // Validate image size (maximum 8 MB)
        if (file.size > 8 * 1024 * 1024) {
            image.value = "";
            preview.removeAttribute("src");
            preview.classList.add("hidden");

            showAlert(
                "scan-msg",
                "Image is too large. Maximum size is 8 MB."
            );

            return;
        }

        // Validate supported image formats
        const allowedTypes = [
            "image/jpeg",
            "image/png",
            "image/webp"
        ];

        if (!allowedTypes.includes(file.type)) {
            image.value = "";
            preview.removeAttribute("src");
            preview.classList.add("hidden");

            showAlert(
                "scan-msg",
                "Please select a JPG, PNG, or WEBP image."
            );

            return;
        }

        // Display selected image
        preview.src = URL.createObjectURL(file);
        preview.classList.remove("hidden");

        hideAlert("scan-msg");
    });


    // ========================================
    // 3. SUBMIT SOIL IMAGE FOR AI ANALYSIS
    // ========================================

    button.addEventListener("click", async () => {
        hideAlert("scan-msg");

        const file = image.files?.[0];

        // Check whether an image is selected
        if (!file) {
            showAlert(
                "scan-msg",
                "Please choose a clear JPG, PNG or WEBP soil image."
            );

            return;
        }

        // Prepare multipart form data
        const form = new FormData();

        form.append("image", file);
        form.append("state_ut", el("state").value);
        form.append("city", el("city").value);
        form.append("crop", el("crop").value);

        // Show loading state
        setLoading(
            "scan-btn",
            true,
            "AI is analyzing…"
        );

        try {
            // Upload image and receive scan results
            const data = await API.uploadSoilScan(form);

            const observations =
                data.ai?.observations || [];

            const confidence =
                data.ai?.confidence ?? 0;

            // ========================================
            // 4. DISPLAY SCAN RESULTS
            // ========================================

            el("scan-result").innerHTML = `
                <div class="scan-result">

                    <div class="result-head">
                        <strong>Soil scan complete</strong>

                        <span class="badge ok">
                            ${Math.round(confidence * 100)}% confidence
                        </span>
                    </div>

                    <h3 style="margin-top: 14px">
                        Visual observations
                    </h3>

                    <ul>
                        ${
                            observations.length
                                ? observations
                                    .map((item) => `<li>${esc(item)}</li>`)
                                    .join("")
                                : "<li>No visual observations returned.</li>"
                        }
                    </ul>

                    <h3>Dataset profile</h3>

                    ${profileCardHTML(data.profile)}

                    <h3>Dataset-based guidance</h3>

                    ${
                        data.recommendations
                            ? `
                                <span class="badge">
                                    ${esc(data.recommendations.label)}
                                </span>

                                <ul>
                                    ${
                                        (
                                            data.recommendations.items || []
                                        )
                                            .map((item) => `<li>${esc(item)}</li>`)
                                            .join("")
                                    }
                                </ul>
                            `
                            : `
                                <p class="muted">
                                    Select a state and city to attach
                                    location guidance.
                                </p>
                            `
                    }

                    <div class="result-actions">
                        <a
                            class="btn primary"
                            href="/analytics?scan=${encodeURIComponent(data.scan_id)}"
                        >
                            Open Analytics Results →
                        </a>

                        <a class="btn" href="/soil-intelligence?scan=${encodeURIComponent(data.scan_id)}">
                            ✦ View Soil Intelligence Report
                        </a>

                        <a class="btn" href="/history">
                            Open History
                        </a>
                    </div>

                </div>
            `;

            // Display success message
            showAlert(
                "scan-msg",
                "Soil image analyzed and saved to your scan history.",
                "success"
            );

        } catch (error) {
            // Handle API or upload errors
            el("scan-result").innerHTML = "";

            showAlert(
                "scan-msg",
                error.message || "Unable to analyze the soil image."
            );

        } finally {
            // Restore button state
            setLoading("scan-btn", false);
        }
    });
});
