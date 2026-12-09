
// =====================================
// 1. SELECT HTML ELEMENTS
// =====================================

const fileInput = document.getElementById("fileInput");

const preview = document.getElementById("preview");

const emptyMessage = document.getElementById("emptyMessage");

const scanButton = document.getElementById("scanButton");

const status = document.getElementById("status");

const downloadButton = document.getElementById("downloadButton");


// Store selected document
let selectedFile = null;

// Store preview URL
let previewURL = null;


// =====================================
// 2. HANDLE FILE UPLOAD
// =====================================

fileInput.addEventListener("change", function () {

    const file = this.files[0];

    if (!file) return;


    // Check file type
    const allowedTypes = [
        "image/jpeg",
        "image/png"
    ];

    if (!allowedTypes.includes(file.type)) {

        status.textContent = "Please select a JPG or PNG image.";

        return;
    }


    // Check file size (10MB)
    if (file.size > 10 * 1024 * 1024) {

        status.textContent = "File must be smaller than 10MB.";

        return;
    }


    selectedFile = file;


    // Remove previous preview URL
    if (previewURL) {
        URL.revokeObjectURL(previewURL);
    }


    // Generate new preview URL
    previewURL = URL.createObjectURL(file);

    preview.src = previewURL;

    preview.hidden = false;

    emptyMessage.hidden = true;


    // Enable scan button
    scanButton.disabled = false;


    // Hide previous download
    downloadButton.hidden = true;

    status.textContent = "Document ready to scan.";

});


// =====================================
// 3. SEND DOCUMENT TO API
// =====================================

scanButton.addEventListener("click", async function () {

    if (!selectedFile) {

        status.textContent = "Please upload a document first.";

        return;
    }


    // Prepare form data
    const formData = new FormData();

    formData.append("file", selectedFile);


    // Update interface
    scanButton.disabled = true;

    downloadButton.hidden = true;

    status.textContent = "Processing your document...";


    try {

        // Send POST request to Flask API
        const response = await fetch(
            "/api/scan",
            {
                method: "POST",
                body: formData
            }
        );


        // Convert response into JavaScript object
        const result = await response.json();


        // Check if request succeeded
        if (!response.ok || !result.success) {

            throw new Error(
                result.message || "Document processing failed."
            );

        }


        // Display success message
        status.textContent = result.message;


        // Set PDF download URL
        downloadButton.href = result.download_url;

        downloadButton.hidden = false;


    } catch (error) {

        status.textContent = error.message;

    } finally {

        // Re-enable button
        scanButton.disabled = false;

    }

});
