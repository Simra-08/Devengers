import { useRef, useState } from "react";
import { uploadDocument } from "../api.js";

export default function UploadSection({ onUploaded }) {
  const fileInputRef = useRef(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [status, setStatus] = useState("");
  const [analyzing, setAnalyzing] = useState(false);

  function handleFileChange(event) {
    setSelectedFile(event.target.files[0] || null);
  }

  async function handleAnalyze() {
    if (!selectedFile) {
      setStatus("Please select a file first.");
      return;
    }

    setAnalyzing(true);
    setStatus("Gemini is analyzing your document...");

    try {
      const data = await uploadDocument(selectedFile);
      setStatus(`✓ ${data.tasks.length} task(s) extracted successfully!`);
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
      await onUploaded();
    } catch (error) {
      console.error(error);
      setStatus("❌ Something went wrong. Make sure the backend is running.");
    } finally {
      setAnalyzing(false);
    }
  }

  return (
    <section className="upload-section">
      <div className="intake-tray">
        <h2>Drop your paperwork here</h2>
        <p>PDF, JPG, PNG, or WEBP.</p>

        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.png,.jpg,.jpeg,.webp"
          hidden
          onChange={handleFileChange}
        />

        <label className="upload-button" onClick={() => fileInputRef.current?.click()}>
          Choose File
        </label>

        <button className="analyze-button" onClick={handleAnalyze} disabled={analyzing}>
          {analyzing ? "Analyzing..." : "✨ Analyze with AI"}
        </button>

        <div className="selected-file">
          {selectedFile ? `Selected: ${selectedFile.name}` : "No file selected"}
        </div>

        {status && <div className="upload-status">{status}</div>}
      </div>
    </section>
  );
}
