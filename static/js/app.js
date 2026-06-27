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
  new Chart(canvas, {
    type,
    data: {
      labels: data.labels,
      datasets: [{
        data: data.values,
        backgroundColor: ["#0f766e", "#2563eb", "#f59e0b", "#dc2626", "#7c3aed", "#475467"],
        borderWidth: 0
      }]
    },
    options: {
      responsive: true,
      plugins: { legend: { display: type === "doughnut" } }
    }
  });
}

document.addEventListener("DOMContentLoaded", function () {
  renderChart("departmentChart", "bar");
  renderChart("statusChart", "doughnut");
});
