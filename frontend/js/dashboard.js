
requireAuth().then(async (user) => {
    // Initialize dashboard
    renderNavbar("dashboard");

    el("welcome").textContent = `Welcome back, ${user.name}`;

    try {
        // Fetch dashboard data simultaneously
        const [stats, scans, searches] = await Promise.all([
            API.getAnalytics(),
            API.getScans(),
            API.getSearchHistory()
        ]);

        // ========================================
        // 1. UPDATE STATISTICS CARDS
        // ========================================
        const d = stats.dataset;

        el("st-scans").textContent = stats.user.total_scans;
        el("st-records").textContent = d.total_records;
        el("st-states").textContent = d.total_states;
        el("st-soils").textContent = stats.soil_types.length;
        el("st-cities").textContent = d.total_cities;
        el("st-crops").textContent = stats.charts.crops.length;

        // ========================================
        // 2. DISPLAY SOIL TYPE STATISTICS
        // ========================================
        const soilRows = stats.charts.soil_type || [];

        el("soil-list").innerHTML = soilRows.length
            ? soilRows
                .map((x) => `
                    <div class="soil-row">
                        <b>${esc(x.label)}</b>
                        <span>${x.count} cases</span>
                    </div>
                `)
                .join("")
            : `<p class="muted">No soil records.</p>`;

        // ========================================
        // 3. DISPLAY RECENT SCANS
        // ========================================
        const rows = (scans.scans || []).slice(0, 5);

        el("recent").innerHTML = rows.length
            ? `
                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Location</th>
                                <th>Soil</th>
                                <th>AI</th>
                            </tr>
                        </thead>

                        <tbody>
                            ${rows.map((s) => `
                                <tr>
                                    <td>
                                        ${esc(
                                            (s.created_at || "")
                                                .slice(0, 16)
                                                .replace("T", " ")
                                        )}
                                    </td>

                                    <td>
                                        ${esc(
                                            [
                                                s.city,
                                                s.state_ut
                                            ]
                                                .filter(Boolean)
                                                .join(", ") || "—"
                                        )}
                                    </td>

                                    <td>
                                        ${esc(
                                            s.soil_type ||
                                            s.profile_soil_type ||
                                            "—"
                                        )}
                                    </td>

                                    <td>
                                        ${
                                            s.confidence != null
                                                ? Math.round(
                                                    s.confidence * 100
                                                ) + "%"
                                                : "—"
                                        }
                                    </td>
                                </tr>
                            `).join("")}
                        </tbody>
                    </table>
                </div>
            `
            : `
                <p class="muted">
                    No scans yet.
                    <a href="/search-scan">
                        Run your first scan →
                    </a>
                </p>
            `;

        // ========================================
        // 4. DISPLAY RECENT SEARCH HISTORY
        // ========================================
        const sr = (searches.searches || []).slice(0, 5);

        el("recent-searches").innerHTML = sr.length
            ? `
                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Location</th>
                                <th>Crop</th>
                                <th>Matches</th>
                            </tr>
                        </thead>

                        <tbody>
                            ${sr.map((s) => `
                                <tr>
                                    <td>
                                        ${esc(
                                            (s.created_at || "")
                                                .slice(0, 16)
                                                .replace("T", " ")
                                        )}
                                    </td>

                                    <td>
                                        ${esc(
                                            [
                                                s.city,
                                                s.state_ut
                                            ]
                                                .filter(Boolean)
                                                .join(", ") || "—"
                                        )}
                                    </td>

                                    <td>
                                        ${esc(s.crop || "All crops")}
                                    </td>

                                    <td>${s.matches}</td>
                                </tr>
                            `).join("")}
                        </tbody>
                    </table>
                </div>
            `
            : `
                <p class="muted">
                    No soil searches saved yet.
                </p>
            `;

    } catch (e) {
        // ========================================
        // 5. HANDLE DASHBOARD ERRORS
        // ========================================
        el("recent").innerHTML = `
            <div class="alert error">
                ${esc(e.message)}
            </div>
        `;
    }
});
