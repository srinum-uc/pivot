import { useEffect, useState } from "react";
import { matchJobsForEmployee, expressInterest, getSkillGap } from "../../services/api";

interface JobMatch {
  job: {
    id: number;
    title: string;
    department: string;
    description: string;
    status: string;
    posted_at: string;
  };
  similarity_score: number;
  match_type: string;
}

const matchTypeBadge: Record<string, string> = {
  direct: "bg-green-100 text-green-800",
  lateral: "bg-blue-100 text-blue-800",
  vertical: "bg-purple-100 text-purple-800",
};

export default function EmployeeDashboard({ employeeId }: { employeeId: number }) {
  const [matches, setMatches] = useState<JobMatch[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedGap, setSelectedGap] = useState<Record<string, unknown> | null>(null);
  const [gapJobId, setGapJobId] = useState<number | null>(null);
  const [gapLoading, setGapLoading] = useState(false);

  useEffect(() => {
    matchJobsForEmployee(employeeId)
      .then(setMatches)
      .finally(() => setLoading(false));
  }, [employeeId]);

  const handleInterest = async (jobId: number) => {
    await expressInterest(employeeId, jobId);
    alert("Interest recorded!");
  };

  const handleGap = async (jobId: number) => {
    setGapJobId(jobId);
    setGapLoading(true);
    try {
      const gap = await getSkillGap(employeeId, jobId);
      setSelectedGap(gap);
    } finally {
      setGapLoading(false);
    }
  };

  if (loading) return <p className="text-gray-500">Finding your matches...</p>;

  if (!matches.length)
    return (
      <p className="text-gray-500">
        No matches yet. Upload your resume first to see job recommendations.
      </p>
    );

  return (
    <div>
      <h1 className="text-2xl font-bold text-maroon-600 mb-6">Your Job Matches</h1>
      <div className="space-y-4">
        {matches.map(({ job, similarity_score, match_type }) => (
          <div key={job.id} className="bg-white rounded-lg shadow p-5 border border-gray-100">
            <div className="flex items-start justify-between">
              <div>
                <h2 className="font-semibold text-lg">{job.title}</h2>
                <p className="text-sm text-gray-500">{job.department}</p>
              </div>
              <div className="flex gap-2 items-center">
                <span className={`text-xs px-2 py-1 rounded-full font-medium ${matchTypeBadge[match_type]}`}>
                  {match_type}
                </span>
                <span className="text-sm font-medium text-gray-700">
                  {Math.round(similarity_score * 100)}% fit
                </span>
              </div>
            </div>
            <p className="mt-2 text-sm text-gray-600 line-clamp-2">{job.description}</p>
            <div className="mt-3 flex gap-3">
              <button
                onClick={() => handleGap(job.id)}
                disabled={gapLoading && gapJobId === job.id}
                className="text-sm px-3 py-1.5 border border-maroon-600 text-maroon-600
                           rounded hover:bg-maroon-600 hover:text-white transition-colors disabled:opacity-50"
              >
                {gapLoading && gapJobId === job.id ? "Analyzing..." : "View Skill Gap"}
              </button>
              <button
                onClick={() => handleInterest(job.id)}
                className="text-sm px-3 py-1.5 bg-maroon-600 text-white rounded
                           hover:bg-maroon-700 transition-colors"
              >
                Express Interest
              </button>
            </div>
          </div>
        ))}
      </div>

      {selectedGap && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div className="bg-white rounded-lg shadow-xl p-6 max-w-lg w-full max-h-[80vh] overflow-y-auto">
            <h2 className="font-bold text-lg mb-1">Skill Gap Analysis</h2>
            {selectedGap.summary && (
              <p className="text-sm text-gray-500 mb-4 italic">{selectedGap.summary as string}</p>
            )}
            <div className="mb-2 flex items-center gap-2">
              <span className="text-sm font-medium text-gray-700">Readiness score:</span>
              <span className="text-lg font-bold text-maroon-600">{selectedGap.readiness_score as number}/100</span>
            </div>
            <div className="space-y-4 text-sm mt-4">
              <div>
                <p className="font-medium text-green-700 mb-1">You already have:</p>
                <ul className="list-disc list-inside text-gray-600 space-y-0.5">
                  {(selectedGap.matched_skills as string[])?.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
              <div>
                <p className="font-medium text-red-700 mb-1">Gaps to close:</p>
                <ul className="list-disc list-inside text-gray-600 space-y-0.5">
                  {(selectedGap.missing_skills as string[])?.map((s, i) => <li key={i}>{s}</li>)}
                </ul>
              </div>
              <div>
                <p className="font-medium text-blue-700 mb-1">Learning path:</p>
                <ol className="space-y-2 text-gray-600">
                  {(selectedGap.learning_path as Array<string | { step?: number; action?: string; resource?: string }>)?.map((item, i) => {
                    const text = typeof item === "string" ? item : item.action ?? "";
                    const resource = typeof item === "object" ? item.resource : undefined;
                    return (
                      <li key={i} className="flex gap-2">
                        <span className="font-medium text-blue-600 shrink-0">{i + 1}.</span>
                        <span>{text}{resource && <span className="text-gray-400"> — {resource}</span>}</span>
                      </li>
                    );
                  })}
                </ol>
              </div>
            </div>
            <button
              onClick={() => setSelectedGap(null)}
              className="mt-5 w-full py-2 bg-gray-100 rounded hover:bg-gray-200"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
