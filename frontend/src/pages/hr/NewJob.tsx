import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createJob } from "../../services/api";

export default function NewJob() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ title: "", department: "", description: "", workday_id: "" });
  const [saving, setSaving] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await createJob({
        ...form,
        workday_id: form.workday_id || undefined,
      });
      navigate("/hr");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-lg">
      <h1 className="text-2xl font-bold text-maroon-600 mb-6">Post New Job</h1>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Job Title</label>
          <input
            required
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Department</label>
          <input
            required
            value={form.department}
            onChange={(e) => setForm({ ...form, department: e.target.value })}
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Workday Job ID (optional)</label>
          <input
            value={form.workday_id}
            onChange={(e) => setForm({ ...form, workday_id: e.target.value })}
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm"
            placeholder="e.g. WD-12345"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Job Description</label>
          <textarea
            required
            rows={8}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            className="w-full border border-gray-300 rounded px-3 py-2 text-sm"
            placeholder="Paste the full job description here — this is used for AI matching"
          />
        </div>
        <button
          type="submit"
          disabled={saving}
          className="w-full py-2 bg-maroon-600 text-white rounded hover:bg-maroon-700
                     disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {saving ? "Posting..." : "Post Job & Index for Matching"}
        </button>
      </form>
    </div>
  );
}
