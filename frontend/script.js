const API_URL = "http://127.0.0.1:8000";

const fileInput = document.getElementById("fileInput");
const selectedFile = document.getElementById("selectedFile");
const analyzeButton = document.getElementById("analyzeButton");
const uploadStatus = document.getElementById("uploadStatus");

const todayCount = document.getElementById("todayCount");
const upcomingCount = document.getElementById("upcomingCount");
const overdueCount = document.getElementById("overdueCount");

const tasksContainer = document.getElementById("tasksContainer");
const refreshButton = document.getElementById("refreshButton");


// ================================
// File selection
// ================================

fileInput.addEventListener("change", () => {

    if (fileInput.files.length > 0) {

        selectedFile.textContent =
            `Selected: ${fileInput.files[0].name}`;

    } else {

        selectedFile.textContent =
            "No file selected";

    }

});


// ================================
// Upload document
// ================================

analyzeButton.addEventListener("click", async () => {

    if (fileInput.files.length === 0) {

        uploadStatus.textContent =
            "Please select a file first.";

        return;
    }

    const file = fileInput.files[0];

    const formData = new FormData();

    formData.append("file", file);

    analyzeButton.disabled = true;
    analyzeButton.textContent = "Analyzing...";

    uploadStatus.textContent =
        "Gemini is analyzing your document...";

    try {

        const response = await fetch(
            `${API_URL}/upload`,
            {
                method: "POST",
                body: formData
            }
        );

        if (!response.ok) {
            throw new Error("Upload failed");
        }

        const data = await response.json();

        uploadStatus.textContent =
            `✓ ${data.tasks.length} task(s) extracted successfully!`;

        fileInput.value = "";

        selectedFile.textContent =
            "No file selected";

        await loadDashboard();

    } catch (error) {

        console.error(error);

        uploadStatus.textContent =
            "❌ Something went wrong. Make sure the backend is running.";

    } finally {

        analyzeButton.disabled = false;

        analyzeButton.textContent =
            "Analyze with AI";

    }

});


// ================================
// Load dashboard
// ================================

async function loadDashboard() {

    try {

        const response = await fetch(
            `${API_URL}/dashboard`
        );

        if (!response.ok) {
            throw new Error("Dashboard request failed");
        }

        const data = await response.json();

        todayCount.textContent =
            data.counts.today;

        upcomingCount.textContent =
            data.counts.upcoming;

        overdueCount.textContent =
            data.counts.overdue;

        displayTasks(data);

    } catch (error) {

        console.error(error);

        tasksContainer.innerHTML = `
            <div class="empty-state">
                <p>Unable to load tasks.</p>
                <span>
                    Make sure your FastAPI backend is running.
                </span>
            </div>
        `;
    }
}


// ================================
// Display tasks
// ================================

function displayTasks(data) {

    const allTasks = [
        ...data.today,
        ...data.upcoming,
        ...data.overdue,
        ...data.no_date
    ];

    if (allTasks.length === 0) {

        tasksContainer.innerHTML = `
            <div class="empty-state">
                <p>No active tasks.</p>
                <span>
                    Upload a document to create a new task.
                </span>
            </div>
        `;

        return;
    }

    tasksContainer.innerHTML = allTasks
        .map(task => createTaskCard(task))
        .join("");
}


// ================================
// Create task card
// ================================

function createTaskCard(task) {

    const priority =
        (task.priority || "Medium").toLowerCase();

    let priorityClass =
        "priority-medium";

    if (priority === "high") {
        priorityClass = "priority-high";
    }

    if (priority === "low") {
        priorityClass = "priority-low";
    }

    return `
        <div class="task-card">

            <div class="task-top">

                <div class="task-title">
                    ${task.task || "Untitled Task"}
                </div>

                <span class="priority ${priorityClass}">
                    ${(task.priority || "Medium").toUpperCase()}
                </span>

            </div>

            <div class="task-description">
                ${task.description || "No description available."}
            </div>

            <div class="task-info">

                <span>
                    📅 ${task.deadline || task.date || "No deadline"}
                </span>

                <span>
                    📍 ${task.location || "No location"}
                </span>

                <span>
                    🏷️ ${task.category || "General"}
                </span>

                ${
                    task.amount
                    ? `<span>💰 ${task.amount}</span>`
                    : ""
                }

                <span>
                    ${getStatusLabel(task.status)}
                </span>

            </div>

            <div class="task-actions">

                <button
                    class="complete-button"
                    onclick="completeTask(${task.id})"
                >
                    ✓ Mark Done
                </button>

            </div>

        </div>
    `;
}


// ================================
// Status label
// ================================

function getStatusLabel(status) {

    if (status === "Today") {
        return "🔴 Today";
    }

    if (status === "Upcoming") {
        return "🟠 Upcoming";
    }

    if (status === "Overdue") {
        return "⚠️ Overdue";
    }

    return "📌 No deadline";
}


// ================================
// Complete task
// ================================

async function completeTask(taskId) {

    try {

        const response = await fetch(
            `${API_URL}/tasks/${taskId}/complete`,
            {
                method: "PATCH"
            }
        );

        if (!response.ok) {
            throw new Error("Could not complete task");
        }

        await loadDashboard();

        uploadStatus.textContent =
            "✓ Task marked as completed.";

    } catch (error) {

        console.error(error);

        alert(
            "Unable to mark task as completed."
        );
    }
}


// ================================
// Refresh
// ================================

refreshButton.addEventListener(
    "click",
    loadDashboard
);


// ================================
// Initial load
// ================================

loadDashboard();