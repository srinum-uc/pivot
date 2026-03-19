import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth, Role } from "../context/AuthContext";

// Sample logins — password is always "uchicago" for all employees
const EMPLOYEE_ACCOUNTS = [
  { id: 1, name: "Alex Johnson",   email: "ajohnson@uchicago.edu",  role: "employee" as Role },
  { id: 2, name: "Maria Garcia",   email: "mgarcia@uchicago.edu",   role: "employee" as Role },
  { id: 3, name: "David Chen",     email: "dchen@uchicago.edu",     role: "employee" as Role },
  { id: 4, name: "Sarah Williams", email: "swilliams@uchicago.edu", role: "employee" as Role },
  { id: 5, name: "James Okafor",   email: "jokafor@uchicago.edu",   role: "employee" as Role },
  { id: 6, name: "Jordan Lee",     email: "jlee@uchicago.edu",      role: "employee" as Role },
];

const HR_ACCOUNT = { id: 0, name: "HR Admin", email: "hr@uchicago.edu", role: "hr" as Role };
const HR_PASSWORD = "hrpivot2024";
const EMP_PASSWORD = "uchicago";

export default function Login({ defaultRole }: { defaultRole: Role }) {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (defaultRole === "hr") {
      if (email === HR_ACCOUNT.email && password === HR_PASSWORD) {
        login(HR_ACCOUNT);
        navigate("/hr");
      } else {
        setError("Invalid HR credentials.");
      }
      return;
    }

    const account = EMPLOYEE_ACCOUNTS.find((a) => a.email === email);
    if (account && password === EMP_PASSWORD) {
      login(account);
      navigate("/employee");
    } else {
      setError("Invalid email or password.");
    }
  };

  const isHR = defaultRole === "hr";

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col items-center justify-center">
      <div className="bg-white rounded-2xl shadow-lg p-8 w-full max-w-sm">
        <div className="text-center mb-6">
          <h1 className="text-2xl font-bold text-maroon-700">UChicago Career Match</h1>
          <p className="text-sm text-gray-500 mt-1">{isHR ? "HR Portal" : "Employee Portal"}</p>
        </div>

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder={isHR ? "hr@uchicago.edu" : "you@uchicago.edu"}
              required
              className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-maroon-400"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              className="w-full border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-maroon-400"
            />
          </div>

          {error && <p className="text-red-600 text-sm">{error}</p>}

          <button
            type="submit"
            className={`w-full py-2 rounded text-white font-medium transition-colors ${isHR ? "bg-gray-800 hover:bg-gray-900" : "bg-maroon-600 hover:bg-maroon-700"}`}
          >
            Sign In
          </button>
        </form>

        {!isHR && (
          <div className="mt-5 p-3 bg-gray-50 rounded-lg text-xs text-gray-500">
            <p className="font-medium mb-1">Sample accounts (password: <span className="font-mono">uchicago</span>)</p>
            {EMPLOYEE_ACCOUNTS.map((a) => (
              <p key={a.id} className="cursor-pointer hover:text-maroon-600" onClick={() => setEmail(a.email)}>
                {a.email}
              </p>
            ))}
          </div>
        )}

        <button
          onClick={() => navigate("/")}
          className="mt-4 w-full text-xs text-gray-400 hover:text-gray-600 text-center"
        >
          ← Back to home
        </button>
      </div>
    </div>
  );
}
