
/* ========================================
   1. GLOBAL VARIABLES
======================================== */

let allItems = [];
let currentTab = "all";


/* ========================================
   2. INITIALIZE HISTORY PAGE
======================================== */

requireAuth().then(async () => {
    renderNavbar("history");

    el("tab-all").onclick = () => setTab("all");
    el("tab-scans").onclick = () => setTab("scan");
    el("tab-searches").onclick = () => setTab("search");

    await loadAll();
});


/* ========================================
   3. LOAD SCANS AND SEARCH HISTORY
======================================== */

async function loadAll() {
    try {
        const [scansResult, historyResult] = await Promise.all([
            API.getScans(),
            API.getSearchHistory()
        ]);

        const scans = (scansResult.scans || []).map((item) => ({
            ...item,
            type: "scan"
        }));

        const searches = (historyResult.searches || []).map((item) => ({
            ...item,
            type: "search"
        }));

        allItems = [...scans, ...searches].sort((a, b) =>
            String(b.created_at || "").localeCompare(
                String(a.created_at || "")
            )
        );

        render();

    } catch (error) {
        showAlert("history-count", error.message);
    }
}


/* ========================================
   4. SWITCH HISTORY TABS
======================================== */

function setTab(tab) {
    currentTab = tab;

    document.querySelectorAll(".tab").forEach((button) => {
        button.classList.remove("active");
    });

    const tabId = {
        all: "tab-all",
        scan: "tab-scans",
        search: "tab-searches"
    }[tab];

    document.getElementById(tabId).classList.add("active");

    render();
}


/* ========================================
   5. RENDER HISTORY RECORDS
======================================== */

function render() {
    const items = currentTab === "all"
        ? allItems
        : allItems.filter((item) => item.type === currentTab);

    const label = currentTab === "scan"
        ? "AI scan"
        : currentTab === "search"
            ? "soil search"
            : "activity";

    el("history-count").textContent =
        `${items.length} ${label} record${items.length === 1 ? "" : "s"}`;

    // Empty state
    if (!items.length) {
        el("rows").innerHTML = `
            <div class="empty">
                No activity yet.
                <a href="/search-scan">
                    Start a soil search or scan →
                </a>
            </div>
        `;

        return;
    }

    // Render scan and search records
    el("rows").innerHTML = items.map((item) => {
        const date = (item.created_at || "")
            .slice(0, 16)
            .replace("T", " ");

        const locationName = [
            item.city,
            item.state_ut
        ]
            .filter(Boolean)
            .join(", ");

        if (item.type === "scan") {
            return `
                <div
                    class="history-row"
                    data-id="${esc(item.id)}"
                    role="button"
                    tabindex="0"
                >
                    <div class="history-icon">🌱</div>

                    <div class="history-main">
                        <b>
                            AI soil scan ·
                            ${esc(item.crop || "Crop not selected")}
                        </b>

                        <small>
                            ${esc(locationName || "Location not set")}
                            · ${esc(date)}
                        </small>
                    </div>

                    <span class="confidence">
                        ${
                            item.confidence != null
                                ? Math.round(item.confidence * 100) + "%"
                                : "Saved"
                        }
                    </span>
                </div>
            `;
        }

        return `
            <div class="history-row">
                <div class="history-icon">⌕</div>

                <div class="history-main">
                    <b>
                        Soil profile search ·
                        ${esc(item.crop || "All crops")}
                    </b>

                    <small>
                        ${esc(locationName || "State selected")}
                        · ${esc(item.soil_type || "All soil types")}
                        · ${esc(date)}
                    </small>
                </div>

                <span class="confidence">
                    ${Number(item.matches) || 0}
                    match${Number(item.matches) === 1 ? "" : "es"}
                </span>
            </div>
        `;
    }).join("");

    // Open scan details when a scan record is clicked.
    document.querySelectorAll("#rows [data-id]").forEach((row) => {
        const openDetails = () => openScan(row.dataset.id);

        row.addEventListener("click", openDetails);

        row.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                openDetails();
            }
        });
    });
}


/* ========================================
   6. OPEN SCAN DETAILS
======================================== */

async function openScan(id) {
    try {
        const result = await API.getScan(id);

        const scan = result.scan;
        const ai = scan.visual_analysis || {};
        const recommendations = scan.recommendations;

        if (!scan) {
            throw new Error("Scan details were not returned.");
        }

        // Build image URL using the scan ID or image endpoint.
        // The image_path must be compatible with your Flask route.
        const imageHTML = scan.image_path
            ? `
                <img
                    class="scan-thumb"
                    src="/api/scan/image/${encodeURIComponent(scan.image_path)}"
                    alt="Soil sample"
                >
            `
            : "";

        const observations = ai.observations || [
            "No observations stored."
        ];

        const recommendationItems = recommendations?.items || [];

        el("detail-body").innerHTML = `
            <div
                style="
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                "
            >
                <h2 style="margin: 0">
                    AI Scan #${esc(scan.id)}
                </h2>

                <button
                    class="btn small"
                    id="close-detail"
                    type="button"
                >
                    Close
                </button>
            </div>

            ${imageHTML}

            <span class="badge ok">
                Confidence
                ${
                    scan.confidence != null
                        ? Math.round(scan.confidence * 100) + "%"
                        : "—"
                }
            </span>

            <h3>AI visual analysis</h3>

            <ul>
                ${observations.map((observation) => `
                    <li>${esc(observation)}</li>
                `).join("")}
            </ul>

            <h3>Dataset information</h3>

            ${profileCardHTML(scan.profile)}

            <h3>Recommendations</h3>

            ${
                recommendations
                    ? `
                        <ul>
                            ${
                                recommendationItems.map((item) => `
                                    <li>${esc(item)}</li>
                                `).join("")
                            }
                        </ul>
                    `
                    : `<p class="muted">—</p>`
            }

            <div class="detail-actions">
                <a
                    class="btn primary"
                    href="/analytics?scan=${encodeURIComponent(scan.id)}"
                >
                    Open Analytics
                </a>

                <a
                    class="btn"
                    href="/export-report?id=${encodeURIComponent(scan.id)}"
                >
                    Printable Report
                </a>
            </div>
        `;

        el("close-detail").addEventListener("click", () => {
            el("detail").close();
        });

        el("detail").showModal();

    } catch (error) {
        showAlert("history-count", error.message);
    }
}
