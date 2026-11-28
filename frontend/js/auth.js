(function () {
  const NAV = [
    ["dashboard", "⌂", "Dashboard", "/dashboard"],
    ["search-scan", "⌕", "Search & Scan", "/search-scan"],
    ["analytics", "◈", "Analytics Results", "/analytics"],
    ["crop-reference", "✿", "Crop Reference", "/crop-reference"],
    ["history", "↺", "Scan & Search History", "/history"],
    ["marketplace", "✦", "Marketplace", "/marketplace"],
    ["export-report", "▣", "Reports", "/export-report"],
    ["soil-intelligence", "✧", "Soil Intelligence", "/soil-intelligence"],
  ];
  window.el = (id) => document.getElementById(id);
  window.esc = (value) => String(value ?? "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#039;");
  window.showAlert=(id,message,type="error")=>{const n=el(id);if(!n)return;n.className=`alert ${type}`;n.textContent=message;n.classList.remove("hidden")};
  window.hideAlert=(id)=>el(id)?.classList.add("hidden");
  window.setLoading=(id,loading,text="Loading…")=>{const b=el(id);if(!b)return;if(loading){b.dataset.originalText=b.textContent;b.disabled=true;b.textContent=text}else{b.disabled=false;b.textContent=b.dataset.originalText||b.textContent}};
  window.profileCardHTML=(p,farmSize="")=>{
    if(!p)return '<p class="muted">No dataset profile available.</p>';
    const row=(l,v)=>`<div class="kv"><span>${esc(l)}</span><strong>${v==null||v===""?"—":esc(v)}</strong></div>`;
    const ph=p.ph_min==null&&p.ph_max==null?p.ph_avg:`${p.ph_min??"—"} to ${p.ph_max??"—"} (avg ${p.ph_avg??"—"})`;
    const moist=p.moisture_min==null&&p.moisture_max==null?p.moisture_avg:`${p.moisture_min??"—"} to ${p.moisture_max??"—"}% (avg ${p.moisture_avg??"—"})`;
    return `<div class="profile-card"><h4>Location</h4>${row("State / UT",p.state_ut)}${row("City",p.city)}${row("Region",p.region)}${farmSize?row("Farm / Land Size",`${farmSize} acres (user provided)`):""}<h4>Soil profile</h4>${row("Soil Type",p.soil_type)}${row("pH",ph)}${row("pH Class",p.ph_class)}${row("Moisture",moist)}${row("Moisture Class",p.moisture_class)}${row("Typical Crops",p.typical_crops)}<p class="muted profile-note">Values are from the AgriVision-AI India Soil Dataset for the selected location; they are not a live field measurement.</p></div>`;
  };
  window.renderNavbar=(active)=>{
    document.body.classList.add("app-body");
    const h=el("navbar"); if(!h)return;
    const u=window.currentUser||{};
    h.innerHTML=`<aside class="app-sidebar"><a class="side-brand" href="/dashboard"><span class="brand-leaf">🌿</span><span class="brand-text">AgriVision <em>AI</em></span></a><nav class="side-links">${NAV.map(([k,i,l,href])=>`<a class="${k===active?"active":""}" href="${href}"><span class="side-icon">${i}</span><span class="side-label">${l}</span></a>`).join("")}</nav><div class="side-footer"><div class="side-user"><span class="avatar">${esc((u.name||"U").slice(0,1).toUpperCase())}</span><div><div class="side-name">${esc(u.name||"User")}</div><div class="side-email">${esc(u.email||"")}</div></div><button class="logout-mini" id="nav-logout" title="Log out">↪</button></div><div class="mode-line"><span>AI engine</span><span class="mode-pill">● Secure</span></div></div></aside>`;
    el("nav-logout")?.addEventListener("click",doLogout);
  };
  window.doLogout=async()=>{try{await API.logout()}catch(_){}finally{location.replace("/login")}};
  window.requireAuth=async()=>{try{const d=await API.me();window.currentUser=d.user;API.setUnauthorizedHandler(()=>location.replace("/login"));return d.user}catch(e){location.replace("/login");throw e}};
  window.redirectIfAuthed=async()=>{try{await API.me();location.replace("/dashboard")}catch(_){} };
})();
