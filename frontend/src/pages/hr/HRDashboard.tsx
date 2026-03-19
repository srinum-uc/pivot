import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listJobsWithStats, getCandidatesForJob, getInterestedEmployees } from "../../services/api";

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
  const [loading, setLoading] = useState(true);
  const [selectedJobId, setSelectedJobId] = useState<number | null>(null);
  const [candidates, setCandidates] = useState<unknown[]>([]);
  const [interested, setInterested] = useState<unknown[]>([]);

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

  if (loading) return <p className="text-gray-500">Loading HR dashboard...</p>;

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-maroon-600">HR Dashboard</h1>
        <Link
          to="/hr/jobs/new"
          className="px-4 py-2 bg-maroon-600 text-white rounded hover:bg-maroon-700"
        >
          + Post New Job
        </Link>
      </div>

      <div className="space-y-3">
        {jobs.map((job) => (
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
              <h3 className="font-medium text-sm text-purple-700 mb-2">AI-Matched Candidates (by fit score)</h3>
              {(candidates as Array<{ employee: { name: string; department: string; current_role: string }; fit_score: number }>).map((c, i) => (
                <div key={i} className="flex justify-between items-center py-2 border-b text-sm">
                  <div>
                    <p className="font-medium">{c.employee.name}</p>
                    <p className="text-gray-500">{c.employee.current_role} · {c.employee.department}</p>
                  </div>
                  <span className="text-green-700 font-medium">{Math.round(c.fit_score * 100)}% fit</span>
                </div>
              ))}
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
    </div>
  );
}
