import { useEffect, useState } from "react";
import { listJobsWithStats, getCandidatesForJob, getInterestedEmployees, sendOutreach, getCandidateBreakdown } from "../../services/api";

interface JobStat {
  id: number;
  title: string;
  department: string;
  status: string;
  posted_at: string;
  interest_count: number;
}

export default function HRDashboard() {
  const [jobs, setJobs] = useState<JobStat[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [selectedJobId, setSelectedJobId] = useState<number | null>(null);
  const [candidates, setCandidates] = useState<unknown[]>([]);
  const [interested, setInterested] = useState<unknown[]>([]);
  const [outreachTarget, setOutreachTarget] = useState<{ employeeId: number; name: string } | null>(null);
  const [outreachMessage, setOutreachMessage] = useState("");
  const [sendingOutreach, setSendingOutreach] = useState(false);
  const [breakdown, setBreakdown] = useState<Record<string, unknown> | null>(null);
  const [breakdownLoadingId, setBreakdownLoadingId] = useState<number | null>(null);

  useEffect(() => {
    listJobsWithStats()
      .then(setJobs)
      .finally(() => setLoading(false));
  }, []);

  const handleViewCandidates = async (jobId: number) => {
    setSelectedJobId(jobId);
    const [c, i] = await Promise.all([
      getCandidatesForJob(jobId),
      getInterestedEmployees(jobId),
    ]);
    setCandidates(c);
    setInterested(i);
  };

  const handleViewBreakdown = async (employeeId: number) => {
    if (!selectedJobId) return;
    setBreakdownLoadingId(employeeId);
    try {
      const data = await getCandidateBreakdown(selectedJobId, employeeId);
      setBreakdown(data);
    } finally {
      setBreakdownLoadingId(null);
    }
  };

  const handleSendOutreach = async () => {
    if (!outreachTarget || !selectedJobId || !outreachMessage.trim()) return;
    setSendingOutreach(true);
    try {
      await sendOutreach(selectedJobId, outreachTarget.employeeId, outreachMessage);
      setOutreachTarget(null);
      setOutreachMessage("");
      alert(`Outreach sent to ${outreachTarget.name}`);
    } finally {
      setSendingOutreach(false);
    }
  };

  if (loading) return <p className="text-gray-500">Loading HR dashboard...</p>;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-maroon-600">HR Dashboard</h1>
      </div>

      <div className="mb-4">
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search by job title..."
          className="w-full border border-gray-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-maroon-400"
        />
      </div>

      <div className="space-y-3">
        {jobs.filter((job) => job.title.toLowerCase().includes(search.toLowerCase())).map((job) => (
          <div key={job.id} className="bg-white rounded-lg shadow p-4 border border-gray-100 flex items-center justify-between">
            <div>
              <h2 className="font-semibold">{job.title}</h2>
              <p className="text-sm text-gray-500">{job.department} · {job.status}</p>
            </div>
            <div className="flex items-center gap-4">
              <span className="text-sm text-gray-600">
                {job.interest_count} interested
              </span>
              <button
                onClick={() => handleViewCandidates(job.id)}
                className="text-sm px-3 py-1.5 border border-maroon-600 text-maroon-600
                           rounded hover:bg-maroon-600 hover:text-white transition-colors"
              >
                View Candidates
              </button>
            </div>
          </div>
        ))}
      </div>

      {selectedJobId && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl p-6 max-w-2xl w-full max-h-[80vh] overflow-y-auto">
            <h2 className="font-bold text-lg mb-4">Candidates</h2>

            <div className="mb-4">
              <h3 className="font-medium text-sm text-purple-700 mb-2">AI-Matched Candidates ≥ 60% fit</h3>
              {(candidates as Array<{ employee: { id: number; name: string; department: string; current_role: string }; fit_score: number }>)
                .filter((c) => c.fit_score >= 0.60)
                .map((c, i) => {
                  const pct = Math.round(c.fit_score * 100);
                  const color = pct >= 85 ? "text-green-700" : pct >= 70 ? "text-blue-700" : "text-gray-500";
                  return (
                    <div key={i} className="flex justify-between items-center py-2 border-b text-sm">
                      <div>
                        <button
                          onClick={() => handleViewBreakdown(c.employee.id)}
                          disabled={breakdownLoadingId === c.employee.id}
                          className="font-medium text-maroon-600 hover:underline text-left disabled:opacity-50"
                        >
                          {breakdownLoadingId === c.employee.id ? "Analyzing..." : c.employee.name}
                        </button>
                        <p className="text-gray-500">{c.employee.current_role} · {c.employee.department}</p>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className={`font-medium ${color}`}>{pct}% fit</span>
                        <button
                          onClick={() => setOutreachTarget({ employeeId: c.employee.id, name: c.employee.name })}
                          className="text-xs px-2 py-1 border border-maroon-600 text-maroon-600
                                     rounded hover:bg-maroon-600 hover:text-white transition-colors"
                        >
                          Contact
                        </button>
                      </div>
                    </div>
                  );
                })}
              {(candidates as Array<{ fit_score: number }>).filter((c) => c.fit_score >= 0.60).length === 0 && (
                <p className="text-sm text-gray-400">No candidates above 60% match threshold.</p>
              )}
            </div>

            <div>
              <h3 className="font-medium text-sm text-blue-700 mb-2">Expressed Interest</h3>
              {(interested as Array<{ name: string; department: string; current_role: string }>).map((e, i) => (
                <div key={i} className="py-2 border-b text-sm">
                  <p className="font-medium">{e.name}</p>
                  <p className="text-gray-500">{e.current_role} · {e.department}</p>
                </div>
              ))}
              {!interested.length && <p className="text-sm text-gray-400">No one has expressed interest yet.</p>}
            </div>

            <button
              onClick={() => setSelectedJobId(null)}
              className="mt-4 w-full py-2 bg-gray-100 rounded hover:bg-gray-200"
            >
              Close
            </button>
          </div>
        </div>
      )}
      {/* Candidate breakdown modal */}
      {breakdown && (() => {
        const b = breakdown as {
          overall_score: number;
          summary: string;
          breakdown: Record<string, { score: number; reasoning: string }>;
          skill_gaps: string[];
          strengths: string[];
        };
        const LABELS: Record<string, string> = {
          relevant_experience: "Relevant Experience",
          quantified_achievements: "Quantified Achievements",
          skills_match: "Skills Match",
          education: "Education",
          formatting_clarity: "Formatting & Clarity",
          tech_specifics: "Tech / Engineering",
        };
        const barColor = (score: number) =>
          score >= 80 ? "bg-green-500" : score >= 60 ? "bg-blue-500" : score >= 40 ? "bg-yellow-500" : "bg-red-400";

        return (
          <div className="fixed inset-0 bg-black/60 flex items-center justify-center p-4 z-[70]">
            <div className="bg-white rounded-xl shadow-2xl p-6 max-w-2xl w-full max-h-[90vh] overflow-y-auto">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h2 className="font-bold text-xl">Match Breakdown</h2>
                  <p className="text-sm text-gray-500 mt-1 italic">{b.summary}</p>
                </div>
                <div className="text-right shrink-0 ml-4">
                  <div className="text-3xl font-bold text-maroon-600">{b.overall_score}</div>
                  <div className="text-xs text-gray-400">/ 100</div>
                </div>
              </div>

              {/* Bar chart */}
              <div className="space-y-3 mb-6">
                {Object.entries(b.breakdown).map(([key, val]) => (
                  <div key={key}>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="font-medium text-gray-700">{LABELS[key] ?? key}</span>
                      <span className="text-gray-500">{val.score}/100</span>
                    </div>
                    <div className="w-full bg-gray-100 rounded-full h-2.5">
                      <div
                        className={`h-2.5 rounded-full transition-all ${barColor(val.score)}`}
                        style={{ width: `${val.score}%` }}
                      />
                    </div>
                    <p className="text-xs text-gray-500 mt-1">{val.reasoning}</p>
                  </div>
                ))}
              </div>

              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="font-semibold text-green-700 mb-1">Strengths</p>
                  <ul className="space-y-1">
                    {b.strengths?.map((s, i) => (
                      <li key={i} className="flex gap-1.5 text-gray-600"><span className="text-green-500 shrink-0">✓</span>{s}</li>
                    ))}
                  </ul>
                </div>
                <div>
                  <p className="font-semibold text-red-600 mb-1">Skill Gaps</p>
                  <ul className="space-y-1">
                    {b.skill_gaps?.map((s, i) => (
                      <li key={i} className="flex gap-1.5 text-gray-600"><span className="text-red-400 shrink-0">✗</span>{s}</li>
                    ))}
                    {!b.skill_gaps?.length && <li className="text-gray-400">No significant gaps</li>}
                  </ul>
                </div>
              </div>

              <button
                onClick={() => setBreakdown(null)}
                className="mt-5 w-full py-2 bg-gray-100 rounded hover:bg-gray-200 text-sm"
              >
                Close
              </button>
            </div>
          </div>
        );
      })()}

      {/* Outreach compose modal */}
      {outreachTarget && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-[60]">
          <div className="bg-white rounded-lg shadow-xl p-6 max-w-md w-full">
            <h3 className="font-bold text-base mb-1">Contact {outreachTarget.name}</h3>
            <p className="text-sm text-gray-500 mb-3">
              They will receive an in-app notification with your message.
            </p>
            <textarea
              rows={4}
              value={outreachMessage}
              onChange={(e) => setOutreachMessage(e.target.value)}
              placeholder="Hi! We think you'd be a great fit for this role..."
              className="w-full border border-gray-300 rounded px-3 py-2 text-sm mb-3"
            />
            <div className="flex gap-2">
              <button
                onClick={handleSendOutreach}
                disabled={sendingOutreach || !outreachMessage.trim()}
                className="flex-1 py-2 bg-maroon-600 text-white rounded hover:bg-maroon-700
                           disabled:opacity-50 disabled:cursor-not-allowed text-sm"
              >
                {sendingOutreach ? "Sending..." : "Send Message"}
              </button>
              <button
                onClick={() => { setOutreachTarget(null); setOutreachMessage(""); }}
                className="flex-1 py-2 bg-gray-100 rounded hover:bg-gray-200 text-sm"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
