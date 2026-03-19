import { useState } from "react";
import { uploadResume, updateEmployee } from "../../services/api";

export default function ResumeUpload({ employeeId }: { employeeId: number }) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [department, setDepartment] = useState("");
  const [currentRole, setCurrentRole] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<"idle" | "uploading" | "done" | "error">("idle");
  const [message, setMessage] = useState("");

  const handleUpload = async () => {
    if (!file || !name.trim()) return;
    setStatus("uploading");
    try {
      await updateEmployee(employeeId, { name, email, department, current_role: currentRole });
      const res = await uploadResume(employeeId, file);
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
      <p className="text-gray-600 mb-6">
        Fill in your profile and upload your latest resume (PDF) to get job matches and career path recommendations.
      </p>

      <div className="space-y-4 mb-6">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Full Name <span className="text-red-500">*</span></label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Jane Smith"
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-maroon-400"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="jsmith@uchicago.edu"
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-maroon-400"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Department</label>
          <input
            type="text"
            value={department}
            onChange={(e) => setDepartment(e.target.value)}
            placeholder="e.g. IT, Finance, Research"
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-maroon-400"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Current Role</label>
          <input
            type="text"
            value={currentRole}
            onChange={(e) => setCurrentRole(e.target.value)}
            placeholder="e.g. Senior Software Engineer"
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-maroon-400"
          />
        </div>
      </div>

      <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center mb-4">
        <input
          type="file"
          accept=".pdf"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4
                     file:rounded file:border-0 file:bg-maroon-600 file:text-white
                     hover:file:bg-maroon-700 cursor-pointer"
        />
        {file && <p className="mt-2 text-sm text-gray-600">{file.name}</p>}
      </div>

      <button
        onClick={handleUpload}
        disabled={!file || !name.trim() || status === "uploading"}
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
