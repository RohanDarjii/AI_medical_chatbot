const form = document.getElementById("consultForm");
const patientText = document.getElementById("patientText");
const imageInput = document.getElementById("imageInput");
const micToggle = document.getElementById("micToggle");
const micStatus = document.getElementById("micStatus");
const micPlayback = document.getElementById("micPlayback");
const statusText = document.getElementById("statusText");
const responseText = document.getElementById("responseText");
const submitButton = document.getElementById("submitButton");
const previewWrap = document.getElementById("previewWrap");
const previewImage = document.getElementById("previewImage");
const audioPlayer = document.getElementById("audioPlayer");
const audioFallback = document.getElementById("audioFallback");
const dropZone = document.getElementById("dropZone");

let mediaRecorder = null;
let audioChunks = [];
let recordedAudioBlob = null;
let recordedAudioUrl = "";

function setStatus(message) {
  statusText.textContent = message;
}

function setLoading(isLoading) {
  submitButton.disabled = isLoading;
  submitButton.textContent = isLoading ? "Analyzing..." : "Get doctor response";
}

function setMicStatus(message) {
  micStatus.textContent = message;
}

function resetRecordedAudio() {
  recordedAudioBlob = null;

  if (recordedAudioUrl) {
    URL.revokeObjectURL(recordedAudioUrl);
    recordedAudioUrl = "";
  }

  micPlayback.classList.add("hidden");
  micPlayback.removeAttribute("src");
}

async function setupMicrophone() {
  if (!navigator.mediaDevices || !window.MediaRecorder) {
    micToggle.disabled = true;
    setMicStatus("Microphone recording is not supported in this browser.");
    return;
  }

  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  mediaRecorder = new MediaRecorder(stream);

  mediaRecorder.addEventListener("dataavailable", (event) => {
    if (event.data && event.data.size > 0) {
      audioChunks.push(event.data);
    }
  });

  mediaRecorder.addEventListener("stop", () => {
    recordedAudioBlob = new Blob(audioChunks, { type: mediaRecorder.mimeType || "audio/webm" });
    audioChunks = [];
    recordedAudioUrl = URL.createObjectURL(recordedAudioBlob);
    micPlayback.src = recordedAudioUrl;
    micPlayback.classList.remove("hidden");
    setMicStatus("Recording captured. You can replay it or submit it with the image.");
  });

  stream.getTracks().forEach((track) => {
    track.addEventListener("ended", () => {
      if (mediaRecorder && mediaRecorder.state === "recording") {
        mediaRecorder.stop();
      }
    });
  });
}

imageInput.addEventListener("change", () => {
  const file = imageInput.files && imageInput.files[0];
  if (!file) {
    previewWrap.classList.add("hidden");
    previewImage.removeAttribute("src");
    return;
  }

  const url = URL.createObjectURL(file);
  previewImage.src = url;
  previewWrap.classList.remove("hidden");
});

dropZone.addEventListener("click", (event) => {
  if (event.target === imageInput) {
    return;
  }

  imageInput.click();
});

micToggle.addEventListener("click", async () => {
  if (!mediaRecorder) {
    setMicStatus("Requesting microphone access...");
    try {
      await setupMicrophone();
    } catch (error) {
      setMicStatus(error.message || "Could not access the microphone.");
      return;
    }
  }

  if (!mediaRecorder) {
    return;
  }

  if (mediaRecorder.state === "inactive") {
    resetRecordedAudio();
    audioChunks = [];
    mediaRecorder.start();
    micToggle.textContent = "Stop recording";
    setMicStatus("Recording... speak clearly into the microphone.");
    return;
  }

  if (mediaRecorder.state === "recording") {
    mediaRecorder.stop();
    micToggle.textContent = "Start recording";
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const formData = new FormData(form);
  const note = patientText.value.trim();
  const file = imageInput.files && imageInput.files[0];

  if (!note && !recordedAudioBlob) {
    setStatus("Add text or record your voice before submitting.");
    patientText.focus();
    return;
  }

  if (!file) {
    setStatus("Upload a skin image to continue.");
    imageInput.focus();
    return;
  }

  if (recordedAudioBlob) {
    const audioFile = new File([recordedAudioBlob], "patient-speech.webm", {
      type: recordedAudioBlob.type || "audio/webm",
    });
    formData.append("audio", audioFile);
  }

  setLoading(true);
  setStatus("Sending the consult to the doctor model...");
  responseText.textContent = recordedAudioBlob
    ? "Processing your image and transcribed speech."
    : "Processing your image and symptoms.";
  audioPlayer.classList.add("hidden");
  audioPlayer.removeAttribute("src");
  audioFallback.textContent = "Generating audio if available...";

  try {
    const response = await fetch("/api/consult", {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "The consult could not be completed.");
    }

    responseText.textContent = data.response || "No response was returned.";

    if (data.transcript) {
      setMicStatus(`Transcript: ${data.transcript}`);
    }

    if (data.audio_url) {
      audioPlayer.src = data.audio_url;
      audioPlayer.classList.remove("hidden");
      audioFallback.textContent = "Audio ready.";
    } else {
      audioFallback.textContent = data.audio_error
        ? `Audio was not generated: ${data.audio_error}`
        : "Audio is not available for this response.";
    }

    setStatus("Consult complete.");
  } catch (error) {
    setStatus(error.message);
    responseText.textContent = "No response yet.";
    audioFallback.textContent = "Audio is not available.";
  } finally {
    setLoading(false);
  }
});