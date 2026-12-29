
import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  BriefcaseBusiness,
  Bell,
  LogOut,
  UserCircle,
  Menu,
  X,
} from "lucide-react";

import { useAuth } from "../../context/AuthContext";

function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();

  const navigate = useNavigate();

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const dashboardRoutes = {
    candidate: "/candidate/dashboard",
    employer: "/employer/dashboard",
    admin: "/admin/dashboard",
  };

  const dashboardPath = dashboardRoutes[user?.role] || "/";

  const navLinkClass = ({ isActive }) =>
    `font-medium transition ${
      isActive
        ? "text-blue-600"
        : "text-gray-700 hover:text-blue-600"
    }`;

  const closeMobileMenu = () => {
    setMobileMenuOpen(false);
  };

  const handleLogout = () => {
    logout();
    closeMobileMenu();
    navigate("/", { replace: true });
  };

  return (
    <header className="sticky top-0 z-50 border-b border-gray-200 bg-white shadow-sm">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6">

        {/* Logo */}
        <Link
          to="/"
          onClick={closeMobileMenu}
          className="flex items-center gap-2"
        >
          <BriefcaseBusiness className="h-7 w-7 text-blue-600" />

          <span className="text-2xl font-bold text-gray-900">
            JobNest
          </span>
        </Link>

        {/* Desktop Navigation */}
        <div className="hidden items-center gap-8 md:flex">
          <NavLink to="/" end className={navLinkClass}>
            Home
          </NavLink>

          <NavLink to="/jobs" className={navLinkClass}>
            Find Jobs
          </NavLink>
        </div>

        {/* Desktop Authentication Actions */}
        <div className="hidden items-center gap-4 md:flex">

          {isAuthenticated ? (
            <>
              {/* Notifications */}
              <Link
                to="/notifications"
                aria-label="Notifications"
                title="Notifications"
                className="rounded-lg p-2 text-gray-600 transition hover:bg-gray-100 hover:text-blue-600"
              >
                <Bell size={21} />
              </Link>

              {/* Dashboard */}
              <Link
                to={dashboardPath}
                className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-gray-700 transition hover:bg-gray-100 hover:text-blue-600"
              >
                <UserCircle size={19} />
                <span>{user?.name}</span>
              </Link>

              {/* Logout */}
              <button
                type="button"
                onClick={handleLogout}
                className="flex items-center gap-2 rounded-lg bg-gray-100 px-4 py-2 text-sm font-medium text-gray-700 transition hover:bg-red-50 hover:text-red-600"
              >
                <LogOut size={17} />
                Logout
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="font-medium text-gray-700 transition hover:text-blue-600"
              >
                Login
              </Link>

              <Link
                to="/register"
                className="rounded-lg bg-blue-600 px-5 py-2.5 font-semibold text-white transition hover:bg-blue-700"
              >
                Sign Up
              </Link>
            </>
          )}
        </div>

        {/* Mobile Menu Button */}
        <button
          type="button"
          onClick={() => setMobileMenuOpen((previous) => !previous)}
          className="rounded-lg p-2 text-gray-700 hover:bg-gray-100 md:hidden"
          aria-label={mobileMenuOpen ? "Close menu" : "Open menu"}
          aria-expanded={mobileMenuOpen}
        >
          {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
        </button>
      </nav>

      {/* Mobile Navigation */}
      {mobileMenuOpen && (
        <div className="border-t border-gray-200 bg-white px-4 py-5 shadow-md md:hidden">

          <div className="flex flex-col gap-4">

            <NavLink
              to="/"
              end
              onClick={closeMobileMenu}
              className={navLinkClass}
            >
              Home
            </NavLink>

            <NavLink
              to="/jobs"
              onClick={closeMobileMenu}
              className={navLinkClass}
            >
              Find Jobs
            </NavLink>

            {isAuthenticated ? (
              <>
                <div className="border-t border-gray-100 pt-4">
                  <p className="text-sm font-semibold text-gray-900">
                    {user?.name}
                  </p>

                  <p className="mt-1 text-xs capitalize text-gray-500">
                    {user?.role} account
                  </p>
                </div>

                <Link
                  to={dashboardPath}
                  onClick={closeMobileMenu}
                  className="flex items-center gap-2 font-medium text-gray-700 hover:text-blue-600"
                >
                  <UserCircle size={19} />
                  Dashboard
                </Link>

                <Link
                  to="/notifications"
                  onClick={closeMobileMenu}
                  className="flex items-center gap-2 font-medium text-gray-700 hover:text-blue-600"
                >
                  <Bell size={19} />
                  Notifications
                </Link>

                <button
                  type="button"
                  onClick={handleLogout}
                  className="flex items-center gap-2 text-left font-medium text-red-600 hover:text-red-700"
                >
                  <LogOut size={18} />
                  Logout
                </button>
              </>
            ) : (
              <div className="flex flex-col gap-3 border-t border-gray-100 pt-4">
                <Link
                  to="/login"
                  onClick={closeMobileMenu}
                  className="font-medium text-gray-700 hover:text-blue-600"
                >
                  Login
                </Link>

                <Link
                  to="/register"
                  onClick={closeMobileMenu}
                  className="w-fit rounded-lg bg-blue-600 px-5 py-2.5 font-semibold text-white hover:bg-blue-700"
                >
                  Sign Up
                </Link>
              </div>
            )}
          </div>
        </div>
      )}
    </header>
  );
}

export default Navbar;
