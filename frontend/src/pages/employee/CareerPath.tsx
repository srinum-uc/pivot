import { useEffect, useState } from "react";
import { getCareerPath } from "../../services/api";

interface PathItem {
  title: string;
  department: string;
  skills_needed: string[];
  timeline: string;
  rationale: string;
}

interface CareerPathData {
  vertical: PathItem;
  lateral: PathItem;
  stretch: PathItem;
}

const pathConfig = {
  vertical: { label: "Vertical Promotion", color: "border-purple-400", badge: "bg-purple-100 text-purple-800" },
  lateral: { label: "Lateral Move", color: "border-blue-400", badge: "bg-blue-100 text-blue-800" },
  stretch: { label: "Stretch Goal", color: "border-gold", badge: "bg-yellow-100 text-yellow-800" },
};

export default function CareerPath({ employeeId }: { employeeId: number }) {
  const [paths, setPaths] = useState<CareerPathData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getCareerPath(employeeId)
      .then(setPaths)
      .finally(() => setLoading(false));
  }, [employeeId]);

  if (loading) return <p className="text-gray-500">Generating your career paths...</p>;
  if (!paths) return <p className="text-gray-500">Upload your resume to see career path suggestions.</p>;

  return (
    <div>
      <h1 className="text-2xl font-bold text-maroon-600 mb-6">Your Career Paths</h1>
      <div className="grid md:grid-cols-3 gap-4">
        {(["vertical", "lateral", "stretch"] as const).map((key) => {
          const item = paths[key];
          const config = pathConfig[key];
          return (
            <div key={key} className={`bg-white rounded-lg shadow p-5 border-t-4 ${config.color}`}>
              <span className={`text-xs px-2 py-1 rounded-full font-medium ${config.badge}`}>
                {config.label}
              </span>
              <h2 className="font-semibold text-lg mt-3">{item.title}</h2>
              <p className="text-sm text-gray-500 mb-2">{item.department}</p>
              <p className="text-sm text-gray-600 italic mb-3">{item.rationale}</p>
              <p className="text-xs text-gray-500 mb-2">Timeline: {item.timeline}</p>
              <div>
                <p className="text-xs font-medium text-gray-700 mb-1">Skills to develop:</p>
                <ul className="text-xs text-gray-600 list-disc list-inside space-y-0.5">
                  {item.skills_needed.map((s) => <li key={s}>{s}</li>)}
                </ul>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
