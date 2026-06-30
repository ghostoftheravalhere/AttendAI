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
  let stream = null;
  let timer = null;
  let inFlight = false;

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
  }

  async function recognizeFrame() {
    if (!stream || !sessionSelect || !sessionSelect.value) {
      statusBox.textContent = "Select an attendance session.";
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
      statusBox.textContent = `${data.name || "Unknown Person"} - ${data.message} (${data.confidence || 0}%)`;
      statusBox.className = response.ok ? "status-box mt-3 status-ok" : "status-box mt-3 status-warn";
    } catch (error) {
      statusBox.textContent = `Recognition error: ${error.message}`;
      statusBox.className = "status-box mt-3 status-warn";
    } finally {
      loading?.classList.add("d-none");
      inFlight = false;
      setProcessing(false);
    }
  }

  start?.addEventListener("click", async function () {
    try {
      start.disabled = true;
      stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      video.srcObject = stream;
      statusBox.textContent = "Recognition running.";
      await recognizeFrame();
      timer = window.setInterval(recognizeFrame, 3000);
    } catch (error) {
      statusBox.textContent = `Camera error: ${error.message}`;
      statusBox.className = "status-box mt-3 status-warn";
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
    setProcessing(false);
    statusBox.textContent = "Camera stopped.";
  });
});
