document.addEventListener("DOMContentLoaded", function () {
  const numberInput = document.querySelector('[data-threshold-input="number"]');
  const rangeInput = document.querySelector('[data-threshold-input="range"]');
  if (!numberInput || !rangeInput) {
    return;
  }

  function normalize(value) {
    const parsed = Number.parseFloat(value || "0.10");
    const bounded = Math.min(1, Math.max(0.1, Number.isNaN(parsed) ? 0.1 : parsed));
    return bounded.toFixed(2);
  }

  function sync(source, target) {
    target.value = normalize(source.value);
  }

  numberInput.addEventListener("input", function () {
    sync(numberInput, rangeInput);
  });

  rangeInput.addEventListener("input", function () {
    sync(rangeInput, numberInput);
  });
});
