
import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

function ProtectedRoute({ allowedRoles, children }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-500">
          Checking authentication...
        </p>
      </div>
    );
  }

  if (!user) {
    return (
      <Navigate
        to="/login"
        replace
        state={{ from: location }}
      />
    );
  }

  // Normalize role before checking permissions.
  const userRole =
    typeof user.role === "string"
      ? user.role.trim().toLowerCase()
      : "";

  const normalizedAllowedRoles = allowedRoles?.map(
    (role) => role.trim().toLowerCase()
  );

  if (
    normalizedAllowedRoles &&
    !normalizedAllowedRoles.includes(userRole)
  ) {
    const dashboardRoutes = {
      candidate: "/candidate/dashboard",
      employer: "/employer/dashboard",
      admin: "/admin/dashboard",
    };

    return (
      <Navigate
        to={dashboardRoutes[userRole] || "/"}
        replace
      />
    );
  }

  return children || <Outlet />;
}

export default ProtectedRoute;
