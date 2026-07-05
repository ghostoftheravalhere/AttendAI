function parseChartData(canvas) {
  const labels = (canvas.dataset.labels || "").split(",").filter(Boolean);
  const values = (canvas.dataset.values || "").split(",").filter(Boolean).map(Number);
  return { labels, values };
}

function renderChart(id, type) {
  const canvas = document.getElementById(id);
  if (!canvas || typeof Chart === "undefined") {
    return;
  }
  const data = parseChartData(canvas);
  const gridColor = "rgba(148, 163, 184, .22)";
  new Chart(canvas, {
    type,
    data: {
      labels: data.labels,
      datasets: [{
        data: data.values,
        backgroundColor: ["#2563eb", "#38bdf8", "#14b8a6", "#f59e0b", "#e11d48", "#7c3aed", "#64748b"],
        borderColor: "#ffffff",
        borderRadius: type === "bar" ? 8 : 0,
        borderWidth: type === "doughnut" ? 3 : 0,
        hoverOffset: type === "doughnut" ? 8 : 0
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: {
          display: type === "doughnut",
          position: "bottom",
          labels: { boxWidth: 12, boxHeight: 12, usePointStyle: true }
        },
        tooltip: {
          backgroundColor: "#101828",
          borderColor: "rgba(255, 255, 255, .14)",
          borderWidth: 1,
          bodySpacing: 6,
          displayColors: true,
          padding: 12,
          cornerRadius: 8,
          titleFont: { weight: "700" },
          usePointStyle: true
        }
      },
      scales: type === "bar" ? {
        x: { grid: { display: false }, ticks: { color: "#667085" } },
        y: { beginAtZero: true, grid: { color: gridColor }, ticks: { precision: 0, color: "#667085" } }
      } : undefined,
      cutout: type === "doughnut" ? "68%" : undefined
    }
  });
  canvas.closest(".chart-panel")?.classList.add("chart-ready");
}

function animateCounters() {
  document.querySelectorAll("[data-counter]").forEach((node) => {
    const suffix = node.dataset.suffix || "";
    const target = Number.parseFloat(node.textContent || "0");
    const decimals = Number.isInteger(target) ? 0 : 2;
    const duration = 900;
    const start = performance.now();

    function tick(now) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      const value = target * eased;
      node.textContent = `${value.toFixed(decimals)}${suffix}`;
      if (progress < 1) {
        requestAnimationFrame(tick);
      } else {
        node.textContent = `${target.toFixed(decimals)}${suffix}`;
      }
    }

    requestAnimationFrame(tick);
  });
}

function setupSidebar() {
  const currentPath = window.location.pathname;
  document.querySelectorAll(".sidebar .nav-link").forEach((link) => {
    const href = link.getAttribute("href") || "";
    if (href !== "/" && currentPath.startsWith(href)) {
      link.classList.add("active");
    } else if (href === "/" && currentPath === "/") {
      link.classList.add("active");
    }
  });
}

function setupToasts() {
  if (typeof bootstrap === "undefined") {
    return;
  }
  document.querySelectorAll(".toast").forEach((toastEl) => {
    bootstrap.Toast.getOrCreateInstance(toastEl).show();
  });
}

function setupButtonRipples() {
  document.querySelectorAll(".btn").forEach((button) => {
    button.addEventListener("pointerdown", (event) => {
      const rect = button.getBoundingClientRect();
      button.style.setProperty("--ripple-x", `${event.clientX - rect.left}px`);
      button.style.setProperty("--ripple-y", `${event.clientY - rect.top}px`);
      button.classList.remove("is-rippling");
      window.requestAnimationFrame(() => button.classList.add("is-rippling"));
    });
  });
}

document.addEventListener("DOMContentLoaded", function () {
  setupSidebar();
  setupToasts();
  setupButtonRipples();
  animateCounters();
  renderChart("departmentChart", "bar");
  renderChart("statusChart", "doughnut");
});
