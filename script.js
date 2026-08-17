const API_BASE = "https://coffee-7anb.onrender.com";
let activeTab = "espresso";
let formType = "espresso";
let entriesCache = [];

const apiKeyInput = document.getElementById("apiKey");

function showApiKeySavedPlaceholder() {
  apiKeyInput.type = 'text';
  apiKeyInput.value = 'Access key saved';
  apiKeyInput.dataset.saved = '1';
}

function showApiKeyEditable(val) {
  apiKeyInput.type = 'password';
  apiKeyInput.value = val || '';
  delete apiKeyInput.dataset.saved;
}

// Initialize api key input: show placeholder if saved
const storedKey = localStorage.getItem('coffee_api_key');
if (storedKey) showApiKeySavedPlaceholder();
else showApiKeyEditable('');

apiKeyInput.addEventListener('focus', () => {
  if (apiKeyInput.dataset.saved === '1') {
    showApiKeyEditable(localStorage.getItem('coffee_api_key') || '');
  }
});

apiKeyInput.addEventListener('blur', () => {
  const val = apiKeyInput.value.trim();
  if (!val) {
    localStorage.removeItem('coffee_api_key');
    showApiKeyEditable('');
    return;
  }
  // Save and show placeholder (don't expose actual key)
  localStorage.setItem('coffee_api_key', val);
  showApiKeySavedPlaceholder();
  fetchEntries();
});

apiKeyInput.addEventListener('input', () => {
  if (apiKeyInput.dataset.saved === '1') return; // ignore input when placeholder shown
  // live-save while editing
  try { localStorage.setItem('coffee_api_key', apiKeyInput.value.trim()); } catch (e) {}
});

function getApiKey() {
  if (apiKeyInput.dataset && apiKeyInput.dataset.saved === '1') return localStorage.getItem('coffee_api_key') || '';
  return apiKeyInput.value.trim();
}

function switchTab(tab) {
  activeTab = tab;
  document.getElementById("tabEspresso").classList.toggle("active", tab === "espresso");
  document.getElementById("tabPourover").classList.toggle("active", tab === "pourover");
  fetchEntries();
}

async function fetchEntries() {
  const key = getApiKey();
  const tableBody = document.getElementById("tableBody");
  const tableHead = document.getElementById("tableHead");
  const loading = document.getElementById("loadingState");
  const empty = document.getElementById("emptyState");

  if (!key) {
    loading.innerText = "Please enter your Access Key above.";
    return;
  }

  loading.style.display = "block";
  empty.style.display = "none";
  tableBody.innerHTML = "";

  // Set Table Headers
  if (activeTab === "espresso") {
    tableHead.innerHTML = `
      <th>Date</th>
      <th>Beans / Roaster</th>
      <th>In / Out</th>
      <th>Time</th>
      <th>Author</th>
      <th>Score</th>
    `;
  } else {
    tableHead.innerHTML = `
      <th>Date</th>
      <th>Beans / Brewer</th>
      <th>Dose / Yield</th>
      <th>Grind</th>
      <th>Author</th>
      <th>Score</th>
    `;
  }

  try {
    const res = await fetch(`${API_BASE}/api/${activeTab}`, {
      headers: { "x-api-key": key }
    });
    if (!res.ok) throw new Error("Failed to load records");
    entriesCache = await res.json();
    loading.style.display = "none";

    if (entriesCache.length === 0) {
      empty.style.display = "block";
      return;
    }

    entriesCache.forEach(item => {
      const tr = document.createElement("tr");
      tr.onclick = () => openEditModal(item);

      const date = item.brew_date ? item.brew_date.substring(0, 10) : (item.created_at ? item.created_at.substring(0, 10) : "-");
      const score = item.score ? `<span class="score-badge">${item.score}</span>` : "-";

      if (activeTab === "espresso") {
        tr.innerHTML = `
          <td><strong>${date}</strong></td>
          <td>${item.beans || "Unknown"} <span style="color:var(--text-muted); font-size:0.8rem;">(${item.roaster || "-"})</span></td>
          <td>${item.dose ? item.dose + "g" : "-"} : ${item.output ? item.output + "g" : "-"}</td>
          <td>${item.overall_time ? item.overall_time + "s" : "-"}</td>
          <td>${item.author}</td>
          <td>${score}</td>
        `;
      } else {
        tr.innerHTML = `
          <td><strong>${date}</strong></td>
          <td>${item.beans || "Unknown"} <span style="color:var(--text-muted); font-size:0.8rem;">(${item.brewer || "-"})</span></td>
          <td>${item.dose ? item.dose + "g" : "-"} / ${item.output_ml ? item.output_ml + "mL" : "-"}</td>
          <td>${item.grind_setting || "-"}</td>
          <td>${item.author}</td>
          <td>${score}</td>
        `;
      }
      tableBody.appendChild(tr);
    });
  } catch (err) {
    loading.innerText = `Error: ${err.message}`;
  }
}

function setFormType(type) {
  formType = type;
  document.querySelectorAll(".field-esp").forEach(el => el.style.display = type === "espresso" ? "block" : "none");
  document.querySelectorAll(".field-po").forEach(el => el.style.display = type === "pourover" ? "block" : "none");
  document.getElementById("formEspBtn").className = type === "espresso" ? "btn btn-primary" : "btn btn-secondary";
  document.getElementById("formPoBtn").className = type === "pourover" ? "btn btn-primary" : "btn btn-secondary";
}

// Compute ratio = output / dose and round to 1 decimal
function computeAndSetRatio() {
  try {
    if (formType !== 'espresso') return;
    const doseEl = document.getElementById('dose_esp');
    const outEl = document.getElementById('output_esp');
    const ratioEl = document.getElementById('ratio');
    if (!doseEl || !outEl || !ratioEl) return;
    const dose = parseFloat(doseEl.value);
    const out = parseFloat(outEl.value);
    if (!dose || !out) {
      ratioEl.value = '';
      return;
    }
    const ratio = Math.round((out / dose) * 10) / 10;
    ratioEl.value = isFinite(ratio) ? ratio : '';
  } catch (e) {
    // ignore
  }
}

// Attach listeners to calculate ratio when dose/output change
['dose_esp','output_esp','dose_po','output_ml'].forEach(id => {
  const el = document.getElementById(id);
  if (!el) return;
  el.addEventListener('input', () => computeAndSetRatio());
});

function openNewModal() {
  document.getElementById("entryForm").reset();
  document.getElementById("entryId").value = "";
  document.getElementById("modalTitle").innerText = "New Coffee Log";
  document.getElementById("methodSelectorWrapper").style.display = "block";
  document.getElementById("btnDelete").style.display = "none";
  document.getElementById("author").value = localStorage.getItem("coffee_author") || "";
  setFormType(activeTab);
  // Load saved form preferences for new entries
  if (!document.getElementById("entryId").value) {
    document.querySelectorAll('#entryForm input, #entryForm textarea, #entryForm select').forEach(el => {
      if (!el.id) return;
      const key = 'coffee_pref_' + el.id;
      const v = localStorage.getItem(key);
      if (v !== null) el.value = v;
    });
  }
  // compute ratio after loading prefills
  computeAndSetRatio();

  document.getElementById("modalBackdrop").classList.add("open");
}

function openEditModal(item) {
  document.getElementById("entryForm").reset();
  document.getElementById("entryId").value = item.id;
  document.getElementById("modalTitle").innerText = `Edit ${activeTab === 'espresso' ? 'Espresso' : 'Pour Over'} #${item.id}`;
  document.getElementById("methodSelectorWrapper").style.display = "none";
  document.getElementById("btnDelete").style.display = "inline-block";

  setFormType(activeTab);

  // Populate common
  document.getElementById("author").value = item.author || "";
  document.getElementById("beans").value = item.beans || "";
  document.getElementById("score").value = item.score !== null ? item.score : "";
  document.getElementById("notes").value = item.notes || "";

  if (activeTab === "espresso") {
    document.getElementById("roast_date").value = item.roast_date ? item.roast_date.substring(0, 10) : "";
    document.getElementById("rest_period").value = item.rest_period || "";
    document.getElementById("roaster").value = item.roaster || "";
    document.getElementById("roast_level_esp").value = item.roast_level || "";
    document.getElementById("process").value = item.process || "";
    document.getElementById("basket").value = item.basket || "";
    document.getElementById("boiler_pressure").value = item.boiler_pressure || "";
    document.getElementById("grind_size").value = item.grind_size || "";
    document.getElementById("grind_speed").value = item.grind_speed || "";
    document.getElementById("dose_esp").value = item.dose || "";
    document.getElementById("output_esp").value = item.output || "";
    document.getElementById("ratio").value = item.ratio || "";
    document.getElementById("preinfusion_time").value = item.preinfusion_time || "";
    document.getElementById("overall_time").value = item.overall_time || "";
  } else {
    document.getElementById("brewer").value = item.brewer || "";
    document.getElementById("filter_type").value = item.filter_type || "";
    document.getElementById("roast_level_po").value = item.roast_level || "";
    document.getElementById("grind_setting").value = item.grind_setting || "";
    document.getElementById("dose_po").value = item.dose || "";
    document.getElementById("output_ml").value = item.output_ml || "";
    document.getElementById("bloom_time").value = item.bloom_time || "";
    document.getElementById("num_pours").value = item.num_pours || "";
  }

  // Recompute ratio after populating values
  computeAndSetRatio();

  document.getElementById("modalBackdrop").classList.add("open");
}

function closeModal() {
  document.getElementById("modalBackdrop").classList.remove("open");
}

async function saveEntry() {
  const key = getApiKey();
  const id = document.getElementById("entryId").value;
  const author = document.getElementById("author").value.trim();

  if (!author) return alert("Author name is required");
  localStorage.setItem("coffee_author", author);

  const val = (id) => document.getElementById(id).value || null;
  const num = (id) => document.getElementById(id).value ? Number(document.getElementById(id).value) : null;

  let payload = {};
  if (formType === "espresso") {
    payload = {
      author: author,
      beans: val("beans"),
      roast_date: val("roast_date"),
      rest_period: val("rest_period"),
      roaster: val("roaster"),
      roast_level: val("roast_level_esp"),
      process: val("process"),
      basket: val("basket"),
      boiler_pressure: num("boiler_pressure"),
      grind_size: num("grind_size"),
      grind_speed: num("grind_speed"),
      dose: num("dose_esp"),
      output: num("output_esp"),
      ratio: num("ratio"),
      preinfusion_time: num("preinfusion_time"),
      overall_time: num("overall_time"),
      score: num("score"),
      notes: val("notes")
    };
  } else {
    payload = {
      author: author,
      beans: val("beans"),
      brewer: val("brewer"),
      filter_type: val("filter_type"),
      roast_level: val("roast_level_po"),
      grind_setting: num("grind_setting"),
      dose: num("dose_po"),
      output_ml: num("output_ml"),
      bloom_time: num("bloom_time"),
      num_pours: num("num_pours"),
      score: num("score"),
      notes: val("notes")
    };
  }

  const isEdit = Boolean(id);
  const method = isEdit ? "PUT" : "POST";
  const endpoint = isEdit ? `${API_BASE}/api/${formType}/${id}` : `${API_BASE}/api/${formType}`;

  try {
    const res = await fetch(endpoint, {
      method: method,
      headers: {
        "Content-Type": "application/json",
        "x-api-key": key
      },
      body: JSON.stringify(payload)
    });
    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.detail || "Save failed");
    }

    // Persist form inputs as defaults for next time
    try {
      document.querySelectorAll('#entryForm input, #entryForm textarea, #entryForm select').forEach(el => {
        if (!el.id || el.id === 'entryId') return;
        const key = 'coffee_pref_' + el.id;
        localStorage.setItem(key, el.value || '');
      });
    } catch (e) {
      // Ignore storage errors
    }

    closeModal();
    switchTab(formType);
  } catch (err) {
    alert(`Error saving: ${err.message}`);
  }
}

async function deleteCurrentEntry() {
  const id = document.getElementById("entryId").value;
  if (!id || !confirm("Are you sure you want to delete this record?")) return;

  try {
    const res = await fetch(`${API_BASE}/api/${activeTab}/${id}`, {
      method: "DELETE",
      headers: { "x-api-key": getApiKey() }
    });
    if (!res.ok) throw new Error("Delete failed");
    closeModal();
    fetchEntries();
  } catch (err) {
    alert(`Error deleting: ${err.message}`);
  }
}

// Initial load
if (getApiKey()) fetchEntries();
