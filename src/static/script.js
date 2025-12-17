const fileInput = document.getElementById("fileInput");
const preview = document.getElementById("preview");
const pdfPreview = document.getElementById("pdfPreview");
const result = document.getElementById("result");

function extract() {
  const file = fileInput.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append("file", file);

  fetch("/extract", {
    method: "POST",
    body: formData
  })
  .then(res => res.json())
  .then(data => {
    result.textContent = data.text;
  });
}

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];
  const url = URL.createObjectURL(file);

  if (file.type === "application/pdf") {
    pdfPreview.src = url;
    pdfPreview.style.display = "block";
    preview.style.display = "none";
  } else {
    preview.src = url;
    preview.style.display = "block";
    pdfPreview.style.display = "none";
  }
});
