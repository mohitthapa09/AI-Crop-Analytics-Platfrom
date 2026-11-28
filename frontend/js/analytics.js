
/* ========================================
   1. GLOBAL VARIABLES
======================================== */

let selectedProfile = null;
let currentFilters = {};
let latestScan = null;


/* ========================================
   2. CROP IMAGE URLS
======================================== */

const CROP_IMAGES = {
    wheat: "https://commons.wikimedia.org/wiki/Special:FilePath/Wheat_Field_in_India.jpg?width=1000",
    rice: "https://commons.wikimedia.org/wiki/Special:FilePath/Rice_Field_Crop.jpg?width=1000",
    maize: "https://commons.wikimedia.org/wiki/Special:FilePath/Maize_Field.jpg?width=1000",
    corn: "https://commons.wikimedia.org/wiki/Special:FilePath/Maize_Field.jpg?width=1000",
    cotton: "https://commons.wikimedia.org/wiki/Special:FilePath/Cotton_Plant.png?width=800",
    sugarcane: "https://commons.wikimedia.org/wiki/Special:FilePath/Sugarcane_Field.jpg?width=1000",
    soybean: "https://commons.wikimedia.org/wiki/Special:FilePath/Soybean_crop_rotation_and_no-till_wheat_residue.jpg?width=900",
    groundnut: "https://commons.wikimedia.org/wiki/Special:FilePath/Groundnut-crop.jpg?width=900",
    peanut: "https://commons.wikimedia.org/wiki/Special:FilePath/Groundnut-crop.jpg?width=900",
    tomato: "https://commons.wikimedia.org/wiki/Special:FilePath/Tomato_Crop.jpg?width=900",
    potato: "https://commons.wikimedia.org/wiki/Special:FilePath/Potato_crop_field_-_geograph.org.uk_-_4564160.jpg?width=900",
    mango: "https://commons.wikimedia.org/wiki/Special:FilePath/Mango_Fruits.JPG?width=1000"
};


/* ========================================
   3. SOIL IMAGE URLS
======================================== */

const SOIL_IMAGES = {
    alluvial: "https://images.unsplash.com/photo-1591857177580-dc82b9ac4e1e?auto=format&fit=crop&w=700&q=80",
    black: "https://images.unsplash.com/photo-1586771107445-d3ca888129ff?auto=format&fit=crop&w=700&q=80",
    red: "https://images.unsplash.com/photo-1473445361085-b9a07f55608b?auto=format&fit=crop&w=700&q=80",
    laterite: "https://images.unsplash.com/photo-1501004318641-b39e6451bec6?auto=format&fit=crop&w=700&q=80",
    mountain: "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=700&q=80"
};


/* ========================================
   4. IMAGE HELPER FUNCTIONS
======================================== */

function imageForCrop(name) {
    const key = String(name || "").toLowerCase().trim();

    return (
        Object.entries(CROP_IMAGES).find(([k]) =>
            key.includes(k)
        )?.[1] || CROP_IMAGES.rice
    );
}

function imageForSoil(name) {
    const key = String(name || "").toLowerCase();

    return (
        Object.entries(SOIL_IMAGES).find(([k]) =>
            key.includes(k)
        )?.[1] || SOIL_IMAGES.alluvial
    );
}


/* ========================================
   5. FILTER HELPERS
======================================== */

function queryFilters() {
    const q = new URLSearchParams(location.search);

    return {
        state: q.get("state") || "",
        city: q.get("city") || "",
        crop: q.get("crop") || "",
        soil_type: q.get("soil_type") || ""
    };
}

function filterParams(filters) {
    const params = new URLSearchParams();

    Object.entries(filters).forEach(([key, value]) => {
        if (value) {
            params.set(key, value);
        }
    });

    return params;
}

function profileForSearch(result) {
    return result?.profile || null;
}


/* ========================================
   6. AGGREGATE SOIL PROFILE
======================================== */

function aggregateProfile(rows, filters, stats) {
    if (!rows?.length) {
        return null;
    }

    const dominant = (items) => items?.[0]?.label || "";

    const ph = rows
        .map((row) => Number(row.ph_avg))
        .filter(Number.isFinite);

    const moisture = rows
        .map((row) => Number(row.moisture_avg))
        .filter(Number.isFinite);

    const crops = [
        ...new Set(
            rows.flatMap((row) =>
                String(row.typical_crops || "")
                    .split(",")
                    .map((crop) => crop.trim())
                    .filter(Boolean)
            )
        )
    ]
        .slice(0, 12)
        .join(", ");

    return {
        state_ut: filters.state || rows[0].state_ut,

        city:
            filters.city ||
            `All ${stats.dataset.total_cities} matching locations`,

        region: filters.state || "Matched search area",

        soil_type:
            dominant(stats.charts.soil_type) ||
            rows[0].soil_type,

        ph_min: null,
        ph_max: null,

        ph_avg: ph.length
            ? (
                ph.reduce((sum, value) => sum + value, 0) /
                ph.length
            ).toFixed(2)
            : null,

        ph_class: dominant(stats.charts.ph_class),

        moisture_min: null,
        moisture_max: null,

        moisture_avg: moisture.length
            ? (
                moisture.reduce((sum, value) => sum + value, 0) /
                moisture.length
            ).toFixed(2)
            : null,

        moisture_class: dominant(stats.charts.moisture_class),

        typical_crops: crops
    };
}


/* ========================================
   7. LOAD ANALYTICS PAGE
======================================== */

async function load() {
    await requireAuth();

    renderNavbar("analytics");

    try {
        currentFilters = queryFilters();

        const params = filterParams(currentFilters);

        const [analytics, searchResult, scans] = await Promise.all([
            API.getAnalytics(
                params.toString()
                    ? `?${params.toString()}`
                    : ""
            ),

            currentFilters.state
                ? API.searchSoil(currentFilters).catch(() => null)
                : Promise.resolve(null),

            API.getScans().catch(() => ({ scans: [] }))
        ]);

        latestScan = scans.scans?.[0] || null;

        selectedProfile =
            profileForSearch(searchResult) ||
            analytics.profile_summary ||
            null;

        if (
            currentFilters.city &&
            currentFilters.state &&
            !selectedProfile
        ) {
            selectedProfile = searchResult?.profile || null;
        }

        if (
            !selectedProfile &&
            latestScan?.profile &&
            !currentFilters.state
        ) {
            selectedProfile = latestScan.profile;
        }

        renderPage(analytics, selectedProfile);
        bindFilters();

    } catch (error) {
        showAlert("report-location", error.message);
    }
}


/* ========================================
   8. RENDER ANALYTICS PAGE
======================================== */

function renderPage(analytics, profile) {
    const dataset = analytics.dataset || {};

    document.title =
        `Analytics Results — ${currentFilters.state || "AgriVision AI"}`;

    el("m-records").textContent = dataset.total_records ?? 0;
    el("m-states").textContent = dataset.total_states ?? 0;
    el("m-soils").textContent = analytics.soil_types?.length ?? 0;
    el("m-cities").textContent = dataset.total_cities ?? 0;
    el("m-ph").textContent = dataset.avg_ph ?? "—";

    el("m-moisture").textContent =
        dataset.avg_moisture == null
            ? "—"
            : `${dataset.avg_moisture}%`;

    const crop =
        currentFilters.crop ||
        profile?.typical_crops?.split(",")[0]?.trim() ||
        "Rice";

    const soil =
        profile?.soil_type ||
        analytics.charts?.soil_type?.[0]?.label ||
        "Soil profile";

    el("search-summary").innerHTML = `
        <b>${esc(currentFilters.state || "All India")}</b>
        <span>|</span>
        <span>City: ${esc(currentFilters.city || "All")}</span>
        <span>|</span>
        <span>Crop: ${esc(currentFilters.crop || "All")}</span>
        <span>|</span>
        <span>Soil: ${esc(currentFilters.soil_type || "All")}</span>
    `;

    el("hero-title").textContent = crop;

    el("hero-subtitle").textContent =
        `${currentFilters.state || "India"} · ` +
        `${currentFilters.city || "All matching locations"} · ` +
        `${soil}. ${dataset.total_records || 0} matching dataset records.`;

    el("crop-hero").style.backgroundImage =
        `url("${imageForCrop(crop)}")`;

    renderProfile(profile, crop);
    renderCharts(analytics.charts || {});
    renderActions(profile);

    el("market-crop").value =
        currentFilters.crop ||
        latestScan?.crop ||
        profile?.typical_crops?.split(",")[0]?.trim() ||
        "";
}


/* ========================================
   9. RENDER SOIL PROFILE
======================================== */

function renderProfile(profile, crop) {
    if (!profile) {
        el("profile").innerHTML = `
            <div class="no-results">
                No matching profile was returned.
                Try a broader state/crop search.
            </div>
        `;
        return;
    }

    const photo = imageForCrop(crop);

    el("profile").innerHTML = `
        <div class="crop-profile">
            <div>
                <div
                    class="crop-photo"
                    style="background-image: url('${photo}')"
                ></div>

                <div
                    class="muted"
                    style="font-size: 9px; margin-top: 5px"
                >
                    Crop image: ${esc(crop)}
                </div>
            </div>

            <div>
                <h2>${esc(crop)}</h2>
                ${profileCardHTML(profile)}
            </div>
        </div>
    `;
}


/* ========================================
   10. RENDER CHARTS
======================================== */

function renderCharts(charts) {
    if (typeof Chart === "undefined") {
        return;
    }

    ["soil-chart", "ph-chart", "moist-chart"].forEach((id) => {
        const canvas = el(id);
        const existingChart = Chart.getChart(canvas);

        if (existingChart) {
            existingChart.destroy();
        }
    });

    const makeChart = (id, type, rows) => {
        return new Chart(el(id), {
            type,

            data: {
                labels: (rows || []).map((item) => item.label),

                datasets: [
                    {
                        data: (rows || []).map((item) => item.count),

                        backgroundColor: [
                            "#19a65a",
                            "#3b82f6",
                            "#f59e0b",
                            "#ef4444",
                            "#8b5cf6",
                            "#14b8a6",
                            "#64748b",
                            "#84cc16"
                        ],

                        borderWidth: 0
                    }
                ]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        display: type === "doughnut",
                        position: "bottom",

                        labels: {
                            boxWidth: 10,
                            font: {
                                size: 9
                            }
                        }
                    }
                },

                scales: type === "bar"
                    ? {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                precision: 0
                            }
                        },

                        x: {
                            grid: {
                                display: false
                            }
                        }
                    }
                    : undefined
            }
        });
    };

    makeChart("soil-chart", "doughnut", charts.soil_type);
    makeChart("ph-chart", "bar", charts.ph_class);
    makeChart("moist-chart", "doughnut", charts.moisture_class);
}


/* ========================================
   11. RENDER RECOMMENDATIONS
======================================== */

function renderActions(profile) {
    if (!profile) {
        el("actions").innerHTML = `
            <div class="action">
                No profile-specific guidance available for this search.
            </div>
        `;
        return;
    }

    API.getRecommendations(
        profile.state_ut,
        profile.city
    )
        .then((result) => {
            const items = result.recommendations?.items || [];

            el("actions").innerHTML = items
                .map((item) => `
                    <div class="action">${esc(item)}</div>
                `)
                .join("") || `
                    <div class="action">
                        Use the dataset values as reference and confirm
                        major input decisions with a soil test.
                    </div>
                `;
        })
        .catch(() => {
            el("actions").innerHTML = `
                <div class="action">
                    Dataset profile loaded. Confirm major input
                    decisions with a laboratory soil test.
                </div>
            `;
        });
}


/* ========================================
   12. BIND FILTERS
======================================== */

function bindFilters() {
    Promise.all([
        API.getStates().catch(() => ({ states: [] })),
        API.getSoilTypes().catch(() => ({ soil_types: [] }))
    ]).then(([stateResult, soilResult]) => {
        const states = stateResult.states || [];
        const soils = soilResult.soil_types || [];

        el("f-state").innerHTML = `
            <option value="">All states / UTs</option>
        ` + states.map((state) => `
            <option
                value="${esc(state)}"
                ${state === currentFilters.state ? "selected" : ""}
            >
                ${esc(state)}
            </option>
        `).join("");

        el("f-soil").innerHTML = `
            <option value="">All soil types</option>
        ` + soils.map((soil) => `
            <option
                value="${esc(soil)}"
                ${soil === currentFilters.soil_type ? "selected" : ""}
            >
                ${esc(soil)}
            </option>
        `).join("");
    });

    el("f-city").value = currentFilters.city;
    el("f-crop").value = currentFilters.crop;

    el("apply-filter").onclick = () => {
        const filters = {
            state: el("f-state").value,
            city: el("f-city").value,
            crop: el("f-crop").value,
            soil_type: el("f-soil").value
        };

        const params = filterParams(filters);

        location.href = `/analytics?${params.toString()}`;
    };

    el("market-generate").onclick = generateListings;

    const scanParam =
        new URLSearchParams(location.search).get("scan");

    const reportParams = filterParams(currentFilters);

    if (scanParam) {
        reportParams.set("scan", scanParam);
    }

    const reportLink = document.getElementById("export-report-link");

    if (reportLink) {
        reportLink.href = `/export-report?${reportParams.toString()}`;
    }
}


/* ========================================
   13. GENERATE MARKETPLACE LISTINGS
======================================== */

function generateListings() {
    const crop =
        el("market-crop").value.trim() ||
        currentFilters.crop ||
        selectedProfile?.typical_crops?.split(",")[0]?.trim() ||
        "Farm produce";

    const acres = el("market-acres").value.trim();
    const price = el("market-price").value.trim();

    const locationName = [
        currentFilters.city || selectedProfile?.city,
        currentFilters.state || selectedProfile?.state_ut
    ]
        .filter(Boolean)
        .join(", ") || "India";

    const soil = selectedProfile?.soil_type || "soil profile available";

    const profileSummary =
        `Dataset profile: ${soil}; ` +
        `pH ${selectedProfile?.ph_avg ?? "—"}; ` +
        `moisture ${selectedProfile?.moisture_avg ?? "—"}%.`;

    const listings = [
        {
            title: "Farm-gate listing",

            text:
                `${crop} available from a local farm.\n\n` +
                `Crop: ${crop}\n` +
                `Location: ${locationName}` +
                (acres ? `\nLand size: ${acres} acres` : "") +
                (price ? `\nPrice: ${price}` : "") +
                `\n${profileSummary}\n\n` +
                "Confirm current stock, quality, harvest date and final terms."
        },

        {
            title: "Quality-focused listing",

            text:
                `Fresh ${crop} with location and soil-profile context.\n\n` +
                `${profileSummary}\n\n` +
                "Ask for a current field/sample check before purchase " +
                "and agree delivery terms."
        },

        {
            title: "Short social listing",

            text:
                `${crop} available — ${locationName}. ` +
                (acres ? `${acres} acres. ` : "") +
                (price ? `Price: ${price}. ` : "") +
                `Soil: ${soil}. Message for availability.`
        }
    ];

    el("market-output").innerHTML = listings
        .map(({ title, text }) => `
            <article class="listing">
                <h3>${esc(title)}</h3>
                <p>${esc(text)}</p>

                <div class="listing-actions">
                    <button
                        class="btn small"
                        data-copy="${encodeURIComponent(text)}"
                    >
                        Copy
                    </button>

                    <button
                        class="btn small"
                        data-download="${encodeURIComponent(text)}"
                    >
                        Save
                    </button>
                </div>
            </article>
        `)
        .join("");

    // Copy listing text
    document.querySelectorAll("[data-copy]").forEach((button) => {
        button.onclick = async () => {
            try {
                await navigator.clipboard.writeText(
                    decodeURIComponent(button.dataset.copy)
                );

                button.textContent = "Copied";
            } catch (error) {
                console.error("Unable to copy listing:", error);
                alert("Copy failed. Please select and copy the listing manually.");
            }
        };
    });

    // Download listing as a text file
    document.querySelectorAll("[data-download]").forEach((button) => {
        button.onclick = () => {
            const text = decodeURIComponent(button.dataset.download);

            const blob = new Blob(
                [text],
                { type: "text/plain;charset=utf-8" }
            );

            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");

            link.href = url;
            link.download = `agrivision-listing-${Date.now()}.txt`;

            link.click();

            setTimeout(() => {
                URL.revokeObjectURL(url);
            }, 500);
        };
    });
}


/* ========================================
   14. INITIALIZE ANALYTICS PAGE
======================================== */

load();
