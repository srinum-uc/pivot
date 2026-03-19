import { useState } from "react";
import { uploadResume } from "../../services/api";

// Hardcoded for hackathon — no auth
const EMPLOYEE_ID = 1;

export default function ResumeUpload() {
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<"idle" | "uploading" | "done" | "error">("idle");
  const [message, setMessage] = useState("");

  const handleUpload = async () => {
    if (!file) return;
    setStatus("uploading");
    try {
      const res = await uploadResume(EMPLOYEE_ID, file);
      setMessage(res.message);
      setStatus("done");
    } catch {
      setMessage("Upload failed. Check your connection and try again.");
      setStatus("error");
    }
  };

  return (
    <div className="max-w-lg">
      <h1 className="text-2xl font-bold text-maroon-600 mb-6">Upload Your Resume</h1>
      <p className="text-gray-600 mb-4">
        Upload your latest resume (PDF) to get job matches and career path recommendations.
      </p>

      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center mb-4">
        <input
          type="file"
          accept=".pdf"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4
                     file:rounded file:border-0 file:bg-maroon-600 file:text-white
                     hover:file:bg-maroon-700 cursor-pointer"
        />
        {file && <p className="mt-3 text-sm text-gray-600">{file.name}</p>}
      </div>

      <button
        onClick={handleUpload}
        disabled={!file || status === "uploading"}
        className="w-full py-2 px-4 bg-maroon-600 text-white rounded
                   hover:bg-maroon-700 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {status === "uploading" ? "Uploading..." : "Upload & Index Resume"}
      </button>

      {message && (
        <p className={`mt-4 text-sm ${status === "error" ? "text-red-600" : "text-green-600"}`}>
          {message}
        </p>
      )}
    </div>
  );
}
