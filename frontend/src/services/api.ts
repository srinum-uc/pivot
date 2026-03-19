import axios from "axios";

const api = axios.create({ baseURL: "/api" });

// --- Employees ---
export const createEmployee = (data: {
  name: string;
  email: string;
  department: string;
  current_role: string;
}) => api.post("/employees/", data).then((r) => r.data);

export const getEmployee = (id: number) =>
  api.get(`/employees/${id}`).then((r) => r.data);

export const uploadResume = (employeeId: number, file: File) => {
  const form = new FormData();
  form.append("file", file);
  return api.post(`/employees/${employeeId}/resume`, form).then((r) => r.data);
};

export const addCertification = (
  employeeId: number,
  cert: { name: string; issuer?: string; obtained_at?: string }
) => api.post(`/employees/${employeeId}/certifications`, cert).then((r) => r.data);

// --- Jobs ---
export const listJobs = () => api.get("/jobs/").then((r) => r.data);

export const createJob = (data: {
  title: string;
  department: string;
  description: string;
  workday_id?: string;
}) => api.post("/jobs/", data).then((r) => r.data);

// --- Matching ---
export const matchJobsForEmployee = (employeeId: number, limit = 10) =>
  api.get(`/matching/${employeeId}/jobs?limit=${limit}`).then((r) => r.data);

export const getSkillGap = (employeeId: number, jobId: number) =>
  api.get(`/matching/${employeeId}/gap/${jobId}`).then((r) => r.data);

export const getCareerPath = (employeeId: number) =>
  api.get(`/matching/${employeeId}/career-path`).then((r) => r.data);

export const expressInterest = (employeeId: number, jobId: number) =>
  api.post(`/matching/${employeeId}/interest/${jobId}`).then((r) => r.data);

// --- HR ---
export const getCandidatesForJob = (jobId: number, limit = 10) =>
  api.get(`/hr/jobs/${jobId}/candidates?limit=${limit}`).then((r) => r.data);

export const getInterestedEmployees = (jobId: number) =>
  api.get(`/hr/jobs/${jobId}/interested`).then((r) => r.data);

export const listJobsWithStats = () =>
  api.get("/hr/jobs").then((r) => r.data);
