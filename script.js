const mediaInput = document.getElementById("media");
const fileTitle = document.getElementById("file-title");
const fileSubtitle = document.getElementById("file-subtitle");
const uploadForm = document.getElementById("upload-form");
const submitButton = document.getElementById("submit-button");

if (mediaInput) {
    mediaInput.addEventListener("change", () => {
        const file = mediaInput.files && mediaInput.files[0];
        if (file) {
            fileTitle.textContent = file.name;
            fileSubtitle.textContent = `${(file.size / (1024 * 1024)).toFixed(2)} MB selected`;
        }
    });
}

if (uploadForm) {
    uploadForm.addEventListener("submit", () => {
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "Analyzing media… please wait";
        }
    });
}
