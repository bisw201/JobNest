
import { Routes, Route, Navigate } from "react-router-dom";

// Public pages
import Home from "./pages/Home";
import Jobs from "./pages/Jobs";
import JobDetails from "./pages/JobDetails";

// Authentication pages
import Login from "./pages/auth/Login";
import Register from "./pages/auth/Register";

// Candidate pages
import CandidateDashboard from "./pages/candidate/CandidateDashboard";
import MyApplications from "./pages/candidate/MyApplications";
import SavedJobs from "./pages/candidate/SavedJobs";

// Employer pages
import EmployerDashboard from "./pages/employer/EmployerDashboard";
import EmployerProfile from "./pages/employer/EmployerProfile";
import ManageJobs from "./pages/employer/ManageJobs";
import CreateJob from "./pages/employer/CreateJob";
import EmployerApplicants from "./pages/employer/EmployerApplicants";

// Admin pages
import AdminDashboard from "./pages/admin/AdminDashboard";
import AdminUsers from "./pages/admin/AdminUsers";
import AdminJobs from "./pages/admin/AdminJobs";

// Shared components
import Notifications from "./pages/Notifications";
import ProtectedRoute from "./components/auth/ProtectedRoute";

function App() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/" element={<Home />} />

      <Route path="/jobs" element={<Jobs />} />

      <Route
        path="/jobs/:jobId"
        element={<JobDetails />}
      />

      {/* Authentication Routes */}
      <Route path="/login" element={<Login />} />

      <Route path="/register" element={<Register />} />

      {/* Notifications */}
      <Route
        path="/notifications"
        element={
          <ProtectedRoute
            allowedRoles={["candidate", "employer", "admin"]}
          >
            <Notifications />
          </ProtectedRoute>
        }
      />

      {/* Candidate Routes */}
      <Route
        path="/candidate/dashboard"
        element={
          <ProtectedRoute allowedRoles={["candidate"]}>
            <CandidateDashboard />
          </ProtectedRoute>
        }
      />

      <Route
        path="/candidate/applications"
        element={
          <ProtectedRoute allowedRoles={["candidate"]}>
            <MyApplications />
          </ProtectedRoute>
        }
      />

      <Route
        path="/candidate/saved-jobs"
        element={
          <ProtectedRoute allowedRoles={["candidate"]}>
            <SavedJobs />
          </ProtectedRoute>
        }
      />

      {/* Employer Routes */}
      <Route
        path="/employer/dashboard"
        element={
          <ProtectedRoute allowedRoles={["employer"]}>
            <EmployerDashboard />
          </ProtectedRoute>
        }
      />

      <Route
        path="/employer/profile"
        element={
          <ProtectedRoute allowedRoles={["employer"]}>
            <EmployerProfile />
          </ProtectedRoute>
        }
      />

      <Route
        path="/employer/jobs"
        element={
          <ProtectedRoute allowedRoles={["employer"]}>
            <ManageJobs />
          </ProtectedRoute>
        }
      />

      <Route
        path="/employer/jobs/create"
        element={
          <ProtectedRoute allowedRoles={["employer"]}>
            <CreateJob />
          </ProtectedRoute>
        }
      />

      <Route
        path="/employer/applicants"
        element={
          <ProtectedRoute allowedRoles={["employer"]}>
            <EmployerApplicants />
          </ProtectedRoute>
        }
      />

      {/* Admin Routes */}
      <Route
        path="/admin/dashboard"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <AdminDashboard />
          </ProtectedRoute>
        }
      />

      <Route
        path="/admin/users"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <AdminUsers />
          </ProtectedRoute>
        }
      />

      <Route
        path="/admin/jobs"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <AdminJobs />
          </ProtectedRoute>
        }
      />

      {/* Fallback Route */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

export default App;
