import { useNavigate } from "react-router-dom";

export default function Landing() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col items-center justify-center gap-10">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-maroon-700 mb-2">UChicago Career Match</h1>
        <p className="text-gray-500 text-lg">Internal career mobility platform</p>
      </div>

      <div className="flex gap-8">
        <button
          onClick={() => navigate("/login/employee")}
          className="w-56 h-40 bg-white border-2 border-maroon-600 rounded-2xl shadow hover:shadow-lg hover:bg-maroon-50 transition-all flex flex-col items-center justify-center gap-3"
        >
          <span className="text-5xl">👤</span>
          <span className="text-xl font-semibold text-maroon-700">Employee</span>
          <span className="text-sm text-gray-500">View matches & career path</span>
        </button>

        <button
          onClick={() => navigate("/login/hr")}
          className="w-56 h-40 bg-white border-2 border-gold rounded-2xl shadow hover:shadow-lg hover:bg-yellow-50 transition-all flex flex-col items-center justify-center gap-3"
        >
          <span className="text-5xl">🏢</span>
          <span className="text-xl font-semibold text-gray-800">HR</span>
          <span className="text-sm text-gray-500">Manage jobs & candidates</span>
        </button>
      </div>
    </div>
  );
}
