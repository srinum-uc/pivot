import { Routes, Route, Link, useNavigate, Navigate } from "react-router-dom";
import NotificationPanel from "./components/NotificationPanel";
import Landing from "./pages/Landing";
import Login from "./pages/Login";
import EmployeeDashboard from "./pages/employee/Dashboard";
import ResumeUpload from "./pages/employee/ResumeUpload";
import CareerPath from "./pages/employee/CareerPath";
import HRDashboard from "./pages/hr/HRDashboard";
import NewJob from "./pages/hr/NewJob";
import { useAuth } from "./context/AuthContext";

function EmployeeLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  if (!user || user.role !== "employee") return <Navigate to="/login/employee" replace />;

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-maroon-600 text-white px-6 py-4 flex gap-6 items-center">
        <button onClick={() => navigate("/")} className="font-bold text-lg text-gold hover:opacity-80">
          UChicago Career Match
        </button>
        <Link to="/employee" className="hover:text-gold transition-colors">My Matches</Link>
        <Link to="/employee/career-path" className="hover:text-gold transition-colors">Career Path</Link>
        <Link to="/employee/resume" className="hover:text-gold transition-colors">Upload Resume</Link>
        <div className="ml-auto flex items-center gap-4">
          <span className="text-sm opacity-80">{user.name}</span>
          <NotificationPanel />
          <button onClick={() => { logout(); navigate("/"); }} className="text-sm hover:text-gold">Sign out</button>
        </div>
      </nav>
      <main className="max-w-5xl mx-auto p-6">
        <Routes>
          <Route path="/" element={<EmployeeDashboard employeeId={user.id} />} />
          <Route path="/resume" element={<ResumeUpload employeeId={user.id} />} />
          <Route path="/career-path" element={<CareerPath employeeId={user.id} />} />
        </Routes>
      </main>
    </div>
  );
}

function HRLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  if (!user || user.role !== "hr") return <Navigate to="/login/hr" replace />;

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-gray-800 text-white px-6 py-4 flex gap-6 items-center">
        <button onClick={() => navigate("/")} className="font-bold text-lg text-gold hover:opacity-80">
          UChicago Career Match
        </button>
        <Link to="/hr" className="hover:text-gold transition-colors">HR Dashboard</Link>
        <Link to="/hr/jobs/new" className="hover:text-gold transition-colors">Post a Job</Link>
        <div className="ml-auto flex items-center gap-4">
          <span className="text-sm opacity-80">{user.name}</span>
          <button onClick={() => { logout(); navigate("/"); }} className="text-sm hover:text-gold">Sign out</button>
        </div>
      </nav>
      <main className="max-w-5xl mx-auto p-6">
        <Routes>
          <Route path="/" element={<HRDashboard />} />
          <Route path="/jobs/new" element={<NewJob />} />
        </Routes>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login/employee" element={<Login defaultRole="employee" />} />
      <Route path="/login/hr" element={<Login defaultRole="hr" />} />
      <Route path="/employee/*" element={<EmployeeLayout />} />
      <Route path="/hr/*" element={<HRLayout />} />
    </Routes>
  );
}
