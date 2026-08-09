const API_URL = "http://127.0.0.1:8000";

async function request(path, options) {
  const response = await fetch(`${API_URL}${path}`, options);

  if (!response.ok) {
    throw new Error(`Request to ${path} failed (${response.status})`);
  }

  return response.json();
}

export function fetchDashboard() {
  return request("/dashboard");
}

export function fetchDailySummary() {
  return request("/daily-summary");
}

export function uploadDocument(file) {
  const formData = new FormData();
  formData.append("file", file);

  return request("/upload", {
    method: "POST",
    body: formData
  });
}

export function completeTask(taskId) {
  return request(`/tasks/${taskId}/complete`, {
    method: "PATCH"
  });
}

export function deleteTask(taskId) {
  return request(`/tasks/${taskId}`, {
    method: "DELETE"
  });
}
