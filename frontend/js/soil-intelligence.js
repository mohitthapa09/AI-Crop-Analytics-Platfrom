requireAuth().then(async () => {
    renderNavbar("soil-intelligence");
    const params = new URLSearchParams(location.search);
    const scanId = params.get("scan");
    const loading = document.getElementById("intel-loading");
    const errorBox = document.getElementById("intel-error");
    const root = document.getElementById("intel-report");
    document.getElementById("print-report").addEventListener("click", () => window.print());
    if (!scanId || !/^\d+$/.test(scanId)) {
        loading.classList.add("hidden"); errorBox.classList.remove("hidden");
        errorBox.className = "card"; errorBox.textContent = "A valid scan ID is required. Open this report from a completed soil scan."; return;
    }
    document.getElementById("download-pdf").href = `/api/intelligence/${encodeURIComponent(scanId)}/pdf`;
    try {
        const result = await API.getSoilIntelligence(scanId);
        const r = result.report, d = r.dataset, loc = r.location;
        const esc = (v) => String(v ?? "—").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
        const pct = (v, max) => Math.max(0, Math.min(100, Number(v) / max * 100 || 0));
        const metric = (label, value, sub) => `<div class="card intel-metric"><span class="muted">${esc(label)}</span><b>${esc(value)}</b><small class="muted">${esc(sub)}</small></div>`;
        const observations = r.visual.observations.length ? r.visual.observations.map(x => `<li>${esc(x)}</li>`).join("") : "<li>No visual observations were recorded.</li>";
        const gauge = (label, value, max, suffix, note) => `<div class="indicator"><div class="indicator-head"><b>${esc(label)}</b><strong>${value == null ? "Not available" : esc(value) + suffix}</strong></div><div class="intel-bar"><span style="width:${pct(value,max)}%"></span></div><small>${esc(note)}</small></div>`;
        const crops = r.crop_recommendations.length ? `<div class="rank-list">${r.crop_recommendations.map((c,i) => `<div class="rank-row"><div class="rank-name"><span class="rank-number">${i+1}</span><div><b>${esc(c.name)}</b><small>${esc(c.rating)}</small></div></div><div class="rank-score">${c.score == null ? "Not scored" : `<b>${c.score}</b><small>/100 indicative</small><div class="intel-bar"><span style="width:${c.score}%"></span></div>`}</div><p class="rank-reason">${esc(c.reason)}</p></div>`).join("")}</div>` : `<p class="intel-note">No typical crops were listed for this location in the selected dataset profile.</p>`;
        const issues = r.problem_detection.map((x,i) => `<article class="intel-item"><div class="issue-top"><span class="intel-tag">${esc(x.level)}</span><b>${esc(x.title)}</b></div><p><b>Evidence:</b> ${esc(x.evidence)}</p><p><b>What it may mean:</b> ${esc(x.meaning)}</p><p><b>Recommended check:</b> ${esc(x.next_step)}</p></article>`).join("");
        const actions = r.actions.map((a,i) => `<article class="intel-item"><div class="issue-top"><span class="intel-tag">${esc(a.priority)} PRIORITY</span><b>${i+1}. ${esc(a.title)}</b></div><p>${esc(a.detail)}</p><p class="intel-note"><b>Why:</b> ${esc(a.why)}</p></article>`).join("");
        const guidance = r.general_guidance.map(x => `<li>${esc(x)}</li>`).join("");
        root.innerHTML = `
          <section class="intel-hero"><span class="intel-tag">AGRI INTELLIGENCE · SCAN #${esc(r.scan_id)}</span><h1>Soil Intelligence & Decision Report</h1><div>${esc(loc.city || "Location not supplied")}, ${esc(loc.state_ut || "")}${loc.region ? ` · ${esc(loc.region)}` : ""}</div><p>Analyze the evidence. Understand the regional profile. Plan the next field checks.</p><div class="hero-meta"><span>Image classification confidence: <b>${r.confidence_percent}%</b></span><span>Regional dataset profile: <b>${esc(d.soil_type)}</b></span></div></section>
          <section class="intel-grid">${metric("Image AI confidence", `${r.confidence_percent}%`, "Image classification only")}${metric("Dataset soil type", d.soil_type, "Regional reference")}${metric("Average dataset pH", d.ph_avg ?? "—", d.ph_class || "No pH class")}${metric("Average dataset moisture", d.moisture_avg == null ? "—" : `${d.moisture_avg}%`, d.moisture_class || "No moisture class")}</section>
          <section class="card intel-card"><div class="section-kicker">01 / EXECUTIVE SUMMARY</div><h2>What this scan tells us</h2><p>The image model classified the upload as a soil sample with <b>${r.confidence_percent}% confidence</b>. The selected regional dataset profile lists <b>${esc(d.soil_type)}</b> soil for this location. The report keeps visual evidence separate from regional reference values so that image confidence is not confused with laboratory accuracy.</p></section>
          <section class="intel-columns"><div class="card intel-card"><div class="section-kicker">02 / IMAGE EVIDENCE</div><h2>Visual observations</h2><ul>${observations}</ul><p class="intel-note">${esc(r.visual.interpretation)}</p></div><div class="card intel-card"><div class="section-kicker">03 / REGIONAL INDICATORS</div><h2>Soil profile at a glance</h2>${gauge("Regional pH reference",d.ph_avg,14,"",`${d.ph_min ?? "—"}–${d.ph_max ?? "—"} · ${d.ph_class || "Class unavailable"}`)}${gauge("Regional moisture reference",d.moisture_avg,100,"% ",`${d.moisture_min ?? "—"}–${d.moisture_max ?? "—"}% · ${d.moisture_class || "Class unavailable"}`)}<p class="intel-note">Source: ${esc(d.source)}. These are regional dataset values, not live measurements from the photograph.</p></div></section>
          <section class="card intel-card"><div class="section-kicker">04 / CROP DECISION SUPPORT</div><h2>Crop suitability screening</h2><p class="intel-note">${esc(r.crop_score_method)}</p>${crops}</section>
          <section class="card intel-card"><div class="section-kicker">05 / DIAGNOSTIC REVIEW</div><h2>Potential soil issues & evidence</h2><p class="intel-note">These are screening signals from the available regional profile and image descriptions—not confirmed diagnoses.</p>${issues}</section>
          <section class="card intel-card"><div class="section-kicker">06 / FIELD ACTION PLAN</div><h2>What to do next</h2>${actions}</section>
          <section class="card intel-card"><div class="section-kicker">07 / REGIONAL GUIDANCE</div><h2>General dataset-based guidance</h2><ul>${guidance || "<li>Use a local laboratory soil test before making input decisions.</li>"}</ul></section>
          <section class="card intel-card"><div class="section-kicker">08 / LIMITATIONS & DATA QUALITY</div><h2>What this AI cannot confirm</h2><p>${esc(r.disclaimer)}</p><div class="limitation-grid"><span>Not measured from photo</span><b>pH · N-P-K · organic carbon · salinity · exact moisture</b><span>Not predicted</span><b>Yield · fertilizer dose · disease · guaranteed crop performance</b></div></section>
          <p class="intel-note report-footer">Generated by AgriVision-AI · Scan #${esc(r.scan_id)}</p>`;
        loading.classList.add("hidden"); root.classList.remove("hidden");
    } catch (err) {
        loading.classList.add("hidden"); errorBox.classList.remove("hidden"); errorBox.className = "card"; errorBox.textContent = err.message || "Unable to build the intelligence report.";
    }
});
