const $ = (selector) => document.querySelector(selector);

let profile = {};
let cachedWeights = [];
let cachedMonth = null;
let resizeTimer = null;

async function api(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options
  });

  if (response.status === 401) {
    location.href = "/login";
    throw new Error("unauthorized");
  }

  if (!response.ok) {
    throw new Error(await response.text());
  }

  return response.json();
}

function toast(message) {
  const element = $("#toast");
  element.textContent = message;
  element.classList.add("show");
  clearTimeout(window.tt);
  window.tt = setTimeout(() => element.classList.remove("show"), 1800);
}

function applyTheme(theme) {
  document.documentElement.dataset.theme = theme || "emerald";
  localStorage.setItem("nf-theme", theme || "emerald");
}

function selectTheme(theme) {
  $("#theme").value = theme;

  document.querySelectorAll(".theme-option").forEach((button) => {
    button.classList.toggle("selected", button.dataset.theme === theme);
  });

  applyTheme(theme);
  redrawCharts();
}

function toggleCustomTarget() {
  const custom = $("#target_mode").value === "custom";
  $("#customTargetWrap").style.display = custom ? "grid" : "none";
  $("#custom_target").disabled = !custom;
}

function fillProfileForm(data) {
  const fields = [
    "display_name", "sex", "age", "weight", "height", "activity", "goal",
    "target_mode", "custom_target", "protein_goal", "carbs_goal", "fat_goal", "theme"
  ];

  fields.forEach((key) => {
    const element = $("#" + key);
    if (element && data[key] !== undefined && data[key] !== null) {
      element.value = data[key];
    }
  });

  $("#accountUsername").value = data.username || "";
  $("#username").textContent = data.display_name || data.username || "utente";
  $("#weightValue").value = data.weight || "";

  selectTheme(data.theme || "emerald");
  toggleCustomTarget();
  setMetrics(data);
}

function setMetrics(data) {
  $("#bmr").textContent = Math.round(Number(data.bmr) || 0) || "—";
  $("#tdee").textContent = Math.round(Number(data.tdee) || 0) || "—";
  $("#target").textContent = Math.round(Number(data.target_calories) || 0) || "—";
  $("#bmi").textContent = Number(data.bmi) > 0
    ? Number(data.bmi).toFixed(1)
    : (data.weight && data.height
        ? (Number(data.weight) / ((Number(data.height) / 100) ** 2)).toFixed(1)
        : "—");
}

async function loadProfile() {
  try {
    profile = await api("/api/profile");
    fillProfileForm(profile);
  } catch (error) {
    toast("Impossibile caricare il profilo");
  }
}

function validProfileBody() {
  const body = {
    display_name: $("#display_name").value.trim(),
    sex: $("#sex").value,
    age: Number($("#age").value),
    weight: Number($("#weight").value),
    height: Number($("#height").value),
    activity: Number($("#activity").value),
    goal: Number($("#goal").value),
    target_mode: $("#target_mode").value,
    custom_target: Number($("#custom_target").value) || 2000,

    // IMPORTANTE: 0 significa davvero AUTOMATICO.
    protein_goal: Number($("#protein_goal").value) || 0,
    carbs_goal: Number($("#carbs_goal").value) || 0,
    fat_goal: Number($("#fat_goal").value) || 0,

    theme: $("#theme").value
  };

  if (!body.age || body.age < 14 || body.age > 100) {
    toast("Controlla l'età");
    return null;
  }
  if (!body.weight || body.weight < 30 || body.weight > 350) {
    toast("Controlla il peso");
    return null;
  }
  if (!body.height || body.height < 120 || body.height > 240) {
    toast("Controlla l'altezza");
    return null;
  }
  if (body.target_mode === "custom" && (body.custom_target < 800 || body.custom_target > 8000)) {
    toast("Controlla le calorie personalizzate");
    return null;
  }

  return body;
}

async function saveProfilePage() {
  const body = validProfileBody();
  if (!body) return;

  try {
    const response = await api("/api/profile", {
      method: "POST",
      body: JSON.stringify(body)
    });

    profile = response;
    fillProfileForm(response);
    await loadMonthStats();
    toast("Profilo, metabolismo e obiettivi aggiornati");
  } catch (error) {
    toast("Errore durante il salvataggio");
  }
}

async function saveWeightFromProfile() {
  const weight = Number($("#weightValue").value);
  const day = $("#weightDay").value;

  if (!day) return toast("Seleziona una data");
  if (!weight || weight < 30 || weight > 350) return toast("Inserisci un peso valido");

  try {
    const response = await api("/api/weight", {
      method: "POST",
      body: JSON.stringify({ day, weight })
    });

    if (response.profile) {
      profile = response.profile;
      fillProfileForm(profile);
    } else {
      $("#weight").value = weight;
    }

    await Promise.all([loadWeights(), loadMonthStats()]);
    toast("Peso salvato e metabolismo ricalcolato");
  } catch (error) {
    toast("Errore durante il salvataggio del peso");
  }
}

async function deleteWeight(day) {
  if (!confirm("Rimuovere il peso del " + day + "?")) return;

  try {
    const response = await api("/api/weight/" + day, { method: "DELETE" });

    if (response.profile) {
      profile = response.profile;
      fillProfileForm(profile);
    }

    await Promise.all([loadWeights(), loadMonthStats()]);
    toast("Peso rimosso");
  } catch (error) {
    toast("Errore durante la rimozione del peso");
  }
}

async function loadWeights() {
  try {
    const response = await api("/api/weights?days=90");
    cachedWeights = response.weights || [];
    renderWeightChart();
    renderWeightList();
  } catch (error) {
    toast("Impossibile caricare lo storico del peso");
  }
}

function renderWeightChart() {
  drawLineChart(
    $("#weightChart"),
    cachedWeights.map((item) => ({
      label: new Date(item.day + "T12:00:00").toLocaleDateString("it-IT", {
        day: "2-digit",
        month: "2-digit"
      }),
      value: Number(item.weight)
    }))
  );
}

function renderWeightList() {
  const items = cachedWeights.slice().reverse().slice(0, 12);

  $("#weightList").innerHTML = items.length
    ? items.map((item) => `
        <div class="weight-row">
          <span>${new Date(item.day + "T12:00:00").toLocaleDateString("it-IT", {
            day: "2-digit",
            month: "long",
            year: "numeric"
          })}</span>
          <strong>${Number(item.weight).toFixed(1)} kg</strong>
          <button class="icon-btn danger-icon" onclick="deleteWeight('${item.day}')">✕</button>
        </div>
      `).join("")
    : '<div class="empty">Nessun peso registrato.</div>';
}

async function loadMonthStats() {
  try {
    cachedMonth = await api("/api/history?days=30");
    const tracked = cachedMonth.days.filter((item) => Number(item.kcal) > 0).length;

    $("#monthAvg").textContent = Math.round(Number(cachedMonth.average) || 0);
    $("#monthTotal").textContent = Math.round(Number(cachedMonth.total) || 0);
    $("#daysTracked").textContent = tracked;

    renderMonthChart();
  } catch (error) {
    toast("Impossibile caricare le statistiche calorie");
  }
}

function renderMonthChart() {
  if (!cachedMonth) return;

  drawBarChart(
    $("#monthChart"),
    cachedMonth.days.map((item) => ({
      label: new Date(item.day + "T12:00:00").getDate().toString(),
      value: Number(item.kcal)
    })),
    Number(cachedMonth.target) || 0
  );
}

function redrawCharts() {
  if (cachedWeights.length) renderWeightChart();
  if (cachedMonth) renderMonthChart();
}

function setupCanvas(canvas) {
  const dpr = window.devicePixelRatio || 1;
  const width = canvas.clientWidth || 900;
  const height = canvas.clientHeight || 340;

  canvas.width = width * dpr;
  canvas.height = height * dpr;

  const ctx = canvas.getContext("2d");
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, width, height);

  return { ctx, width, height };
}

function colors() {
  const style = getComputedStyle(document.documentElement);
  return {
    primary: style.getPropertyValue("--green").trim() || "#1f8f5f",
    secondary: style.getPropertyValue("--green2").trim() || "#68c58f",
    line: style.getPropertyValue("--line").trim() || "#ddd",
    muted: style.getPropertyValue("--muted").trim() || "#777"
  };
}

function drawBarChart(canvas, data, target = 0) {
  if (!canvas) return;

  const { ctx, width, height } = setupCanvas(canvas);
  const color = colors();
  const pad = { left: 38, right: 15, top: 20, bottom: 34 };
  const chartWidth = width - pad.left - pad.right;
  const chartHeight = height - pad.top - pad.bottom;
  const max = Math.max(target, ...data.map((item) => item.value), 100);

  ctx.strokeStyle = color.line;
  for (let i = 0; i <= 4; i++) {
    const y = pad.top + chartHeight * i / 4;
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(width - pad.right, y);
    ctx.stroke();
  }

  if (target) {
    const y = pad.top + chartHeight - target / max * chartHeight;
    ctx.setLineDash([6, 5]);
    ctx.strokeStyle = color.muted;
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(width - pad.right, y);
    ctx.stroke();
    ctx.setLineDash([]);
  }

  const gap = 4;
  const barWidth = Math.max(4, (chartWidth - gap * (data.length - 1)) / data.length);

  data.forEach((item, index) => {
    const barHeight = item.value / max * chartHeight;
    const x = pad.left + index * (barWidth + gap);
    const y = pad.top + chartHeight - barHeight;

    ctx.fillStyle = color.primary;
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(x, y, barWidth, barHeight, Math.min(5, barWidth / 2));
    else ctx.rect(x, y, barWidth, barHeight);
    ctx.fill();

    if (data.length <= 10 || index % 5 === 0) {
      ctx.fillStyle = color.muted;
      ctx.font = "11px system-ui";
      ctx.textAlign = "center";
      ctx.fillText(item.label, x + barWidth / 2, height - 10);
    }
  });
}

function drawLineChart(canvas, data) {
  if (!canvas) return;

  const { ctx, width, height } = setupCanvas(canvas);
  const color = colors();

  if (!data.length) {
    ctx.fillStyle = color.muted;
    ctx.font = "15px system-ui";
    ctx.textAlign = "center";
    ctx.fillText("Registra il peso per vedere il grafico", width / 2, height / 2);
    return;
  }

  const pad = { left: 45, right: 20, top: 25, bottom: 38 };
  const chartWidth = width - pad.left - pad.right;
  const chartHeight = height - pad.top - pad.bottom;
  const values = data.map((item) => item.value);
  const min = Math.min(...values) - 1;
  const max = Math.max(...values) + 1;
  const range = Math.max(2, max - min);

  ctx.strokeStyle = color.line;
  for (let i = 0; i <= 4; i++) {
    const y = pad.top + chartHeight * i / 4;
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(width - pad.right, y);
    ctx.stroke();

    ctx.fillStyle = color.muted;
    ctx.font = "11px system-ui";
    ctx.textAlign = "right";
    ctx.fillText((max - range * i / 4).toFixed(1), pad.left - 7, y + 4);
  }

  const points = data.map((item, index) => ({
    x: pad.left + (data.length === 1 ? chartWidth / 2 : index * chartWidth / (data.length - 1)),
    y: pad.top + (max - item.value) / range * chartHeight,
    ...item
  }));

  ctx.strokeStyle = color.primary;
  ctx.lineWidth = 3;
  ctx.beginPath();
  points.forEach((point, index) => {
    if (index === 0) ctx.moveTo(point.x, point.y);
    else ctx.lineTo(point.x, point.y);
  });
  ctx.stroke();

  points.forEach((point, index) => {
    ctx.fillStyle = color.secondary;
    ctx.beginPath();
    ctx.arc(point.x, point.y, 5, 0, Math.PI * 2);
    ctx.fill();

    if (data.length < 16 || index % Math.ceil(data.length / 12) === 0) {
      ctx.fillStyle = color.muted;
      ctx.font = "11px system-ui";
      ctx.textAlign = "center";
      ctx.fillText(point.label, point.x, height - 12);
    }
  });
}

async function initProfilePage() {
  applyTheme(localStorage.getItem("nf-theme") || "emerald");
  await loadProfile();
  await Promise.all([loadWeights(), loadMonthStats()]);
}

window.addEventListener("resize", () => {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(redrawCharts, 150);
});

initProfilePage();
