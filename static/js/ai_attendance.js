function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(";").shift();
  return "";
}

document.addEventListener("DOMContentLoaded", function () {
  const video = document.getElementById("aiVideo");
  const canvas = document.getElementById("aiCanvas");
  const start = document.getElementById("startCamera");
  const stop = document.getElementById("stopCamera");
  const statusBox = document.getElementById("aiStatus");
  const loading = document.getElementById("aiLoading");
  const sessionSelect = document.getElementById("id_session");
  const confidenceBar = document.getElementById("aiConfidenceBar");
  const confidenceLabel = document.getElementById("aiConfidenceLabel");
  let stream = null;
  let timer = null;
  let inFlight = false;

  function updateConfidence(value) {
    const confidence = Math.max(0, Math.min(100, Number.parseFloat(value || 0)));
    if (confidenceBar) {
      confidenceBar.style.width = `${confidence}%`;
    }
    if (confidenceLabel) {
      confidenceLabel.textContent = `${confidence.toFixed(confidence % 1 === 0 ? 0 : 2)}%`;
    }
  }

  function setStatus(message, tone) {
    statusBox.textContent = message;
    statusBox.className = `status-box mt-3 ${tone || ""}`.trim();
  }

  function setProcessing(processing) {
    if (start) {
      start.disabled = processing || Boolean(stream);
      start.innerHTML = processing
        ? '<span class="spinner-border spinner-border-sm me-2"></span>Processing'
        : '<i class="bi bi-play-circle"></i> Start Recognition';
    }
    if (sessionSelect) {
      sessionSelect.disabled = processing;
    }
    if (stop) {
      stop.disabled = !stream;
    }
  }

  async function recognizeFrame() {
    if (!stream || !sessionSelect || !sessionSelect.value) {
      setStatus("Select an attendance session before starting recognition.", "status-warn");
      return;
    }
    if (inFlight) {
      return;
    }
    inFlight = true;
    setProcessing(true);
    loading?.classList.remove("d-none");
    try {
      canvas.width = video.videoWidth || 640;
      canvas.height = video.videoHeight || 480;
      canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
      const frame = canvas.toDataURL("image/jpeg", 0.86);
      const formData = new FormData();
      formData.append("frame", frame);
      formData.append("session", sessionSelect.value);
      const response = await fetch("/ai/test/", {
        method: "POST",
        headers: { "X-CSRFToken": getCookie("csrftoken") },
        body: formData
      });
      const data = await response.json();
      updateConfidence(data.confidence);
      const resultTone = data.status === "DUPLICATE"
        ? "status-duplicate"
        : data.status === "MARKED"
          ? "status-ok"
          : "status-warn";
      const resultName = data.name || "Unknown Person";
      setStatus(`${resultName} - ${data.message} (${data.confidence || 0}% confidence)`, resultTone);
    } catch (error) {
      updateConfidence(0);
      setStatus(`Recognition error: ${error.message}`, "status-warn");
    } finally {
      loading?.classList.add("d-none");
      inFlight = false;
      setProcessing(false);
    }
  }

  start?.addEventListener("click", async function () {
    try {
      if (!sessionSelect || !sessionSelect.value) {
        setStatus("Select an attendance session before starting recognition.", "status-warn");
        return;
      }
      start.disabled = true;
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error("Camera access is not supported in this browser.");
      }
      stream = await navigator.mediaDevices.getUserMedia({
        video: { width: { ideal: 1280 }, height: { ideal: 720 }, facingMode: "user" },
        audio: false
      });
      video.srcObject = stream;
      setStatus("Recognition running. Keep the face centered and well lit.", "status-duplicate");
      setProcessing(false);
      await recognizeFrame();
      timer = window.setInterval(recognizeFrame, 3000);
    } catch (error) {
      setStatus(`Camera error: ${error.message}`, "status-warn");
      start.disabled = false;
      setProcessing(false);
    }
  });

  stop?.addEventListener("click", function () {
    window.clearInterval(timer);
    timer = null;
    if (stream) {
      stream.getTracks().forEach((track) => track.stop());
      stream = null;
    }
    start.disabled = false;
    loading?.classList.add("d-none");
    inFlight = false;
    updateConfidence(0);
    setProcessing(false);
    setStatus("Camera stopped.", "");
  });
});
