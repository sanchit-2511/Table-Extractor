// Frontend is served BY the same FastAPI app, so calls are relative — no
// separate API_URL needed. This means when your client opens one link,
// everything just works.

const dropzone = document.getElementById("dropzone");
const dropzoneText = document.getElementById("dropzone-text");
const fileInput = document.getElementById("file-input");
const extractBtn = document.getElementById("extract-btn");
const statusEl = document.getElementById("status");

let selectedFile = null;

dropzone.addEventListener("click", () => fileInput.click());

dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));

dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropzone.classList.remove("dragover");
  if (e.dataTransfer.files.length) setFile(e.dataTransfer.files[0]);
});

fileInput.addEventListener("change", () => {
  if (fileInput.files.length) setFile(fileInput.files[0]);
});

function setFile(file) {
  selectedFile = file;
  dropzoneText.textContent = `Selected: ${file.name}`;
  extractBtn.disabled = false;
  setStatus("", "");
}

function setStatus(msg, type) {
  statusEl.textContent = msg;
  statusEl.className = `status ${type}`;
}

extractBtn.addEventListener("click", async () => {
  if (!selectedFile) return;

  const format = document.querySelector('input[name="format"]:checked').value;

  extractBtn.disabled = true;
  setStatus("Extracting table… this can take a few seconds.", "");

  const formData = new FormData();
  formData.append("file", selectedFile);

  try {
    const res = await fetch(`/extract?output_format=${format}`, {
      method: "POST",
      body: formData,
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || "Extraction failed");
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `extracted.${format}`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);

    setStatus("Done! Your file has been downloaded.", "success");
  } catch (e) {
    setStatus(e.message, "error");
  } finally {
    extractBtn.disabled = false;
  }
});
