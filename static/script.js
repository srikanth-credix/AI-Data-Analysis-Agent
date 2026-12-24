
const csvFile = document.getElementById("csvFile");
const excelFile = document.getElementById("excelFile");

const csvFileList = document.getElementById("csvFileList");
const excelFileList = document.getElementById("excelFileList");
const fileCount = document.getElementById("fileCount");
const totalSize = document.getElementById("totalSize");
const uploadProgressBar = document.getElementById("uploadProgressBar");
const submitFiles = document.getElementById("submitFiles");
const selectedFiles = [];

const MAX_FILES = 3;
const MAX_TOTAL_SIZE = 50 * 1024 * 1024;
function updateUploadSummary() {

    const total = selectedFiles.reduce(
        (sum, file) => sum + file.size, 0
    );

    const sizeInMB = (total / (1024 * 1024)).toFixed(2);

    fileCount.textContent = `${selectedFiles.length} / ${MAX_FILES} files`;

    totalSize.textContent = `${sizeInMB} MB / 50 MB`;

    const percentage = (total / MAX_TOTAL_SIZE) * 100;

    uploadProgressBar.style.width = percentage + "%";

    submitFiles.disabled = selectedFiles.length === 0;
}
function renderFiles() {

    csvFileList.innerHTML = "";
    excelFileList.innerHTML = "";

    selectedFiles.forEach((file, index) => {

        const item = document.createElement("div");
        item.className = "selected-file";

        const fileName = document.createElement("span");
        fileName.textContent = file.name;

        const removeButton = document.createElement("button");
        removeButton.textContent = "Remove";
        removeButton.type = "button";

        removeButton.addEventListener("click", function () {
            selectedFiles.splice(index, 1);
            renderFiles();
        });

        item.appendChild(fileName);
        item.appendChild(removeButton);

        if (file.type === "text/csv" || file.name.toLowerCase().endsWith(".csv")) {
            csvFileList.appendChild(item);
        } else {
            excelFileList.appendChild(item);
        }

    });

        updateUploadSummary();

}

function handleFileSelection(input, allowedExtensions) {

    input.addEventListener("change", function () {

        const files = Array.from(this.files);

        for (const file of files) {

            const extension = file.name.split(".").pop().toLowerCase();

            if (!allowedExtensions.includes(extension)) {
                alert("Invalid file format: " + file.name);
                continue;
            }

            if (selectedFiles.length >= MAX_FILES) {
                alert("You can upload a maximum of 3 files.");
                break;
            }

            const alreadyExists = selectedFiles.some(
                item => item.name === file.name && item.size === file.size
            );

            if (alreadyExists) {
                alert("This file is already selected: " + file.name);
                continue;
            }

            const currentTotalSize = selectedFiles.reduce(
                (total, item) => total + item.size, 0
            );

            if (currentTotalSize + file.size > MAX_TOTAL_SIZE) {
                alert("Combined file size cannot exceed 50 MB.");
                continue;
            }

            selectedFiles.push(file);
        }

        renderFiles();
        this.value = "";

    });

}

handleFileSelection(csvFile, ["csv"]);
handleFileSelection(excelFile, ["xlsx", "xls"]);
submitFiles.addEventListener("click", async function () {

    if (selectedFiles.length === 0) {
        alert("Please select at least one file.");
        return;
    }

    const formData = new FormData();

    selectedFiles.forEach(file => {
        formData.append("files", file);
    });

    submitFiles.disabled = true;
    submitFiles.textContent = "Uploading...";

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Upload failed.");
        }
window.datasetSummary = result.results.map(file => `
    Dataset: ${file.filename}
    Rows: ${file.rows}
    Columns: ${file.columns.join(", ")}
`).join("\n");

window.analysisResults = result.results;

       displayResults(result);

    } catch (error) {

        alert(error.message);

    } finally {

        submitFiles.disabled = selectedFiles.length === 0;
        submitFiles.textContent = "Analyze datasets";

    }

});
function displayResults(result) {

    const resultsSection = document.getElementById("resultsSection");
    const resultsContainer = document.getElementById("resultsContainer");

    resultsContainer.innerHTML = "";

    result.results.forEach(dataset => {

        const card = document.createElement("section");
        card.className = "result-card";

        const title = document.createElement("h3");
        title.textContent = dataset.filename;
        card.appendChild(title);

        const chartGrid = document.createElement("div");
        chartGrid.className = "chart-grid";

        if (!dataset.charts || dataset.charts.length === 0) {
            const empty = document.createElement("p");
            empty.className = "chart-empty";
            empty.textContent = "No suitable data available for graphs.";
            card.appendChild(empty);
        } else {
            dataset.charts.forEach((path, index) => {
                const figure = document.createElement("figure");
                figure.className = "chart-card";

                const image = document.createElement("img");
                const filename = path.split("/").pop();
                const name = filename.replace(/\.png$/i, "").replace(/^\d+_/, "").replace(/_/g, " ");
                image.alt = name
                    ? `${name} in ${dataset.filename}`
                    : `Graph ${index + 1} for ${dataset.filename}`;
                image.src = "/static/" + path.split("/").map(encodeURIComponent).join("/");
                const link = document.createElement("a");
                link.href = image.src;
                link.target = "_blank";
                link.rel = "noopener";
                link.className = "chart-link";
                link.setAttribute("aria-label", `Open full-size graph: ${image.alt}`);
                image.width = 960;
                image.height = 600;
                image.loading = "lazy";
                image.addEventListener("error", () => {
                    const error = document.createElement("p");
                    error.className = "chart-empty";
                    error.textContent = "This graph could not be loaded.";
                    link.replaceWith(error);
                });

                link.appendChild(image);
                figure.appendChild(link);
                chartGrid.appendChild(figure);
            });
            card.appendChild(chartGrid);
        }

        resultsContainer.appendChild(card);

    });

    resultsSection.hidden = false;

    resultsSection.scrollIntoView({
        behavior: "smooth"
    });
}
const chatInput = document.getElementById("chatInput");
const sendChat = document.getElementById("sendChat");
const chatMessages = document.getElementById("chat-messages");

sendChat.addEventListener("click", sendMessage);

chatInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});

async function sendMessage() {
    const question = chatInput.value.trim();

    if (!question || sendChat.disabled) return;

    addMessage(question, "user-message");

    chatInput.value = "";
    sendChat.disabled = true;
    sendChat.textContent = "Thinking...";

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: question,
                dataset_summary: window.datasetSummary || "",
                analysis_results: window.analysisResults || {}
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Something went wrong.");
        }

        addMessage(result.answer, "ai-message");

    } catch (error) {
        addMessage(error.message, "ai-message");
    } finally {
        sendChat.disabled = false;
        sendChat.textContent = "Send";
    }
}

function addMessage(message, className) {
    const messageElement = document.createElement("div");

    messageElement.className = className;
    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}