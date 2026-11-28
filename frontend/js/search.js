
/* ========================================
   1. INITIALIZE SEARCH & SCAN PAGE
======================================== */

requireAuth().then(async () => {
    renderNavbar("search-scan");

    // Load dropdown data simultaneously
    await Promise.all([
        loadStates(),
        loadSoilTypes(),
        loadCrops()
    ]);

    // Register event listeners
    el("state").addEventListener("change", onStateChange);
    el("search-btn").addEventListener("click", doSearch);
});


/* ========================================
   2. LOAD STATES AND UNION TERRITORIES
======================================== */

async function loadStates() {
    try {
        const { states } = await API.getStates();

        el("state").innerHTML = `
            <option value="">Select State / UT</option>
        ` + states.map((state) => `
            <option value="${esc(state)}">${esc(state)}</option>
        `).join("");

    } catch (error) {
        showAlert("search-msg", error.message);
    }
}


/* ========================================
   3. LOAD SOIL TYPES
======================================== */

async function loadSoilTypes() {
    try {
        const { soil_types } = await API.getSoilTypes();

        // Populate soil dropdown
        el("soil_type").innerHTML = `
            <option value="All">All</option>
        ` + soil_types.map((soil) => `
            <option value="${esc(soil)}">${esc(soil)}</option>
        `).join("");

        // Soil type color palette
        const palette = {
            "Alluvial":
                "linear-gradient(135deg, #c9b477, #8c6d39)",

            "Black (Regur)":
                "linear-gradient(135deg, #2b2521, #0e0d0c)",

            "Red & Yellow":
                "linear-gradient(135deg, #c36b48, #8f3421)",

            "Laterite":
                "linear-gradient(135deg, #ad6043, #71301f)",

            "Mountain / Forest":
                "linear-gradient(135deg, #65705d, #26372d)",

            "Arid / Desert":
                "linear-gradient(135deg, #d5b17d, #8c6846)",

            "Saline / Alkaline":
                "linear-gradient(135deg, #aaa58c, #6f725c)",

            "Peaty / Marshy":
                "linear-gradient(135deg, #5c5a4a, #282c25)"
        };

        // Render soil selection cards
        el("soil-options").innerHTML = `
            <label class="soil-choice">
                <input
                    type="radio"
                    name="soilpick"
                    value="All"
                    checked
                >

                <div
                    class="soil-swatch"
                    style="background: linear-gradient(135deg, #dce8df, #6f8d78)"
                ></div>

                <span>All soil types</span>
            </label>
        ` + soil_types.map((soil) => `
            <label class="soil-choice">
                <input
                    type="radio"
                    name="soilpick"
                    value="${esc(soil)}"
                >

                <div
                    class="soil-swatch"
                    style="background: ${palette[soil] || "linear-gradient(135deg, #7c8a7a, #354436)"}"
                ></div>

                <span>${esc(soil)}</span>
            </label>
        `).join("");

        // Synchronize soil cards with the dropdown
        document.querySelectorAll(
            'input[name="soilpick"]'
        ).forEach((radio) => {
            radio.addEventListener("change", () => {
                el("soil_type").value = radio.value;
            });
        });

        el("soil_type").value = "All";

    } catch (error) {
        showAlert("search-msg", error.message);
    }
}


/* ========================================
   4. LOAD AVAILABLE CROPS
======================================== */

async function loadCrops() {
    try {
        const { crops } = await API.getCrops();

        el("crop").innerHTML = `
            <option value="">All crops</option>
        ` + crops.map((crop) => `
            <option value="${esc(crop)}">${esc(crop)}</option>
        `).join("");

    } catch (error) {
        showAlert("search-msg", error.message);
    }
}


/* ========================================
   5. LOAD CITIES WHEN STATE CHANGES
======================================== */

async function onStateChange() {
    const state = el("state").value;
    const citySelect = el("city");

    // Reset city dropdown
    citySelect.disabled = true;

    citySelect.innerHTML = `
        <option value="">
            ${state ? "Loading…" : "Select state first"}
        </option>
    `;

    if (!state) {
        return;
    }

    try {
        const { cities } = await API.getCities(state);

        citySelect.innerHTML = `
            <option value="">All cities</option>
        ` + cities.map((city) => `
            <option value="${esc(city)}">${esc(city)}</option>
        `).join("");

        citySelect.disabled = false;

    } catch (error) {
        showAlert("search-msg", error.message);

        citySelect.innerHTML = `
            <option value="">Unable to load cities</option>
        `;
    }
}


/* ========================================
   6. SEARCH SOIL DATABASE
======================================== */

async function doSearch() {
    hideAlert("search-msg");

    // Validate state selection
    if (!el("state").value) {
        showAlert(
            "search-msg",
            "Please select a state / UT."
        );

        return;
    }

    setLoading(
        "search-btn",
        true,
        "Searching database…"
    );

    try {
        // Collect search filters
        const filters = {
            state: el("state").value,
            city: el("city").value,
            crop: el("crop").value,
            soil_type: el("soil_type").value
        };

        // Search soil records
        const result = await API.searchSoil(filters);

        const profile = result.profile;
        const matches = result.matches;

        if (!profile) {
            throw new Error(
                "No soil profile was returned. Try different filters."
            );
        }

        // Update soil measurements when available
        if (profile.ph_avg != null) {
            el("ph-display").value = profile.ph_avg;
        }

        if (profile.moisture_avg != null) {
            el("moist-display").value = profile.moisture_avg;
        }

        // Prepare analytics navigation
        const params = new URLSearchParams({
            state: filters.state,
            city: filters.city,
            crop: filters.crop,
            soil_type: filters.soil_type
        });

        // Display matching profile and navigation buttons
        el("search-result").innerHTML = `
            <div class="scan-result">

                ${
                    matches > 1
                        ? `
                            <p
                                class="muted"
                                style="font-size: 10px"
                            >
                                ${esc(matches)} dataset records matched;
                                the first matching location profile
                                is shown.
                            </p>
                        `
                        : ""
                }

                ${profileCardHTML(
                    profile,
                    el("farm_size").value.trim()
                )}

                <div class="result-actions">
                    <a
                        class="btn primary"
                        href="/analytics?${params.toString()}"
                    >
                        Open Analytics Results →
                    </a>

                    <a class="btn" href="/history">
                        View Search History
                    </a>
                </div>

            </div>
        `;

        showAlert(
            "search-msg",
            "Soil profile found and search saved to history.",
            "success"
        );

    } catch (error) {
        el("search-result").innerHTML = "";

        showAlert(
            "search-msg",
            error.message
        );

    } finally {
        setLoading("search-btn", false);
    }
}
