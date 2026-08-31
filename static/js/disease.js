// Plant Disease Detection Module
let selectedDiseaseFile = null;

function handleDiseaseFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        selectedDiseaseFile = file;
        previewDiseaseImage(URL.createObjectURL(file));
        document.getElementById("disease-selected-sample").value = "";
    }
}

function previewDiseaseImage(url) {
    const previewContainer = document.getElementById("disease-img-preview");
    const previewImg = document.getElementById("disease-preview-element");
    const placeholder = document.getElementById("disease-upload-placeholder");
    
    if (previewImg) previewImg.src = url;
    if (placeholder) placeholder.classList.add("hidden");
    if (previewContainer) previewContainer.classList.remove("hidden");
    
    const runBtn = document.getElementById("btn-run-diagnosis");
    if (runBtn) runBtn.disabled = false;
}

function testSampleLeaf(sampleFilename, cropHint) {
    const url = `/static/samples/${sampleFilename}`;
    previewDiseaseImage(url);
    
    document.getElementById("disease-selected-sample").value = sampleFilename;
    document.getElementById("disease-crop-hint").value = cropHint || "";
    selectedDiseaseFile = null;
    
    showToast(`Loaded ${cropHint || 'sample'} test leaf photo`, "info");
}

function runDiseaseDiagnosis() {
    const scanRadar = document.getElementById("scan-radar-overlay");
    const resultsPanel = document.getElementById("disease-results-panel");
    const runBtn = document.getElementById("btn-run-diagnosis");
    const sampleName = document.getElementById("disease-selected-sample")?.value;
    const cropHint = document.getElementById("disease-crop-hint")?.value;

    const formData = new FormData();
    if (selectedDiseaseFile) {
        formData.append("image", selectedDiseaseFile);
    } else if (sampleName) {
        formData.append("sample_name", sampleName);
    } else {
        showToast("Please upload an image or choose a sample leaf first", "error");
        return;
    }

    if (cropHint) formData.append("crop_hint", cropHint);

    runBtn.disabled = true;
    if (scanRadar) scanRadar.classList.remove("hidden");
    if (resultsPanel) resultsPanel.classList.add("hidden");

    fetch("/api/disease/detect", {
        method: "POST",
        headers: authToken ? { "Authorization": `Bearer ${authToken}` } : {},
        body: formData
    })
    .then(res => res.json())
    .then(diag => {
        setTimeout(() => {
            if (scanRadar) scanRadar.classList.add("hidden");
            runBtn.disabled = false;
            displayDiagnosisResults(diag);
        }, 1200);
    })
    .catch(() => {
        if (scanRadar) scanRadar.classList.add("hidden");
        runBtn.disabled = false;
        showToast("Diagnosis failed. Check image format.", "error");
    });
}

function displayDiagnosisResults(diag) {
    const resultsPanel = document.getElementById("disease-results-panel");
    if (!resultsPanel) return;

    document.getElementById("diag-crop-name").textContent = diag.crop;
    document.getElementById("diag-disease-name").textContent = (currentLang === 'hi' && diag.disease_hi) ? diag.disease_hi : diag.disease;
    document.getElementById("diag-confidence").textContent = `${diag.confidence}% Match`;
    
    const severityBadge = document.getElementById("diag-severity");
    severityBadge.textContent = diag.severity;
    if (diag.severity.includes("Severe")) {
        severityBadge.className = "px-3 py-1 rounded-full text-xs font-black bg-rose-100 text-rose-800 border border-rose-200";
    } else if (diag.severity === "Healthy") {
        severityBadge.className = "px-3 py-1 rounded-full text-xs font-black bg-emerald-100 text-emerald-800 border border-emerald-200";
    } else {
        severityBadge.className = "px-3 py-1 rounded-full text-xs font-black bg-amber-100 text-amber-800 border border-amber-200";
    }

    document.getElementById("diag-symptoms").textContent = diag.symptoms;
    document.getElementById("diag-organic").textContent = diag.organic_remedy;
    document.getElementById("diag-chemical").textContent = diag.chemical_remedy;
    document.getElementById("diag-prevention").textContent = diag.prevention;

    resultsPanel.classList.remove("hidden");
    resultsPanel.scrollIntoView({ behavior: "smooth" });
    showToast("Plant diagnosis complete!", "success");
}
