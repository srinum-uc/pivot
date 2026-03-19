import { Routes, Route, Link } from "react-router-dom";
import EmployeeDashboard from "./pages/employee/Dashboard";
import ResumeUpload from "./pages/employee/ResumeUpload";
import CareerPath from "./pages/employee/CareerPath";
import HRDashboard from "./pages/hr/HRDashboard";
import NewJob from "./pages/hr/NewJob";

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-maroon-600 text-white px-6 py-4 flex gap-6 items-center">
        <span className="font-bold text-lg text-gold">UChicago Career Match</span>
        <Link to="/" className="hover:text-gold transition-colors">My Matches</Link>
        <Link to="/career-path" className="hover:text-gold transition-colors">Career Path</Link>
        <Link to="/resume" className="hover:text-gold transition-colors">Upload Resume</Link>
        <Link to="/hr" className="ml-auto hover:text-gold transition-colors">HR View</Link>
      </nav>
      <main className="max-w-5xl mx-auto p-6">
        <Routes>
          <Route path="/" element={<EmployeeDashboard />} />
          <Route path="/resume" element={<ResumeUpload />} />
          <Route path="/career-path" element={<CareerPath />} />
          <Route path="/hr" element={<HRDashboard />} />
          <Route path="/hr/jobs/new" element={<NewJob />} />
        </Routes>
      </main>
    </div>
  );
}
