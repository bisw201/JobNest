
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Users,
  BriefcaseBusiness,
  CheckCircle2,
  Clock3,
  XCircle,
  RefreshCw,
  ArrowRight,
  ShieldCheck,
  UserCheck,
  Building2,
} from "lucide-react";

import Navbar from "../../components/layout/Navbar";
import Footer from "../../components/layout/Footer";

import {
  getAllUsers,
  getAllAdminJobs,
} from "../../services/adminService";

function StatCard({ title, value, icon: Icon, color, description }) {
  return (
    <div className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500">
            {title}
          </p>

          <p className="mt-3 text-3xl font-bold text-gray-900">
            {value}
          </p>
        </div>

        <div className={`rounded-xl p-3 ${color}`}>
          <Icon size={24} />
        </div>
      </div>

      <p className="mt-3 text-xs text-gray-500">
        {description}
      </p>
    </div>
  );
}

const formatDate = (value) => {
  if (!value) return "Not available";

  return new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
};

const userStatusStyles = {
  active: "bg-green-50 text-green-700",
  inactive: "bg-red-50 text-red-700",
};

const jobStatusStyles = {
  draft: "bg-amber-50 text-amber-700",
  published: "bg-green-50 text-green-700",
  closed: "bg-gray-100 text-gray-700",
};

function AdminDashboard() {
  const [users, setUsers] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDashboard = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [usersData, jobsData] = await Promise.all([
        getAllUsers(),
        getAllAdminJobs(),
      ]);

      setUsers(Array.isArray(usersData) ? usersData : []);
      setJobs(Array.isArray(jobsData) ? jobsData : []);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load admin dashboard data."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  const totalUsers = users.length;

  const totalCandidates = users.filter(
    (user) => user.role === "candidate"
  ).length;

  const totalEmployers = users.filter(
    (user) => user.role === "employer"
  ).length;

  const activeUsers = users.filter(
    (user) => user.is_active
  ).length;

  const inactiveUsers = users.filter(
    (user) => !user.is_active
  ).length;

  const totalJobs = jobs.length;

  const publishedJobs = jobs.filter(
    (job) => job.status === "published"
  ).length;

  const draftJobs = jobs.filter(
    (job) => job.status === "draft"
  ).length;

  const closedJobs = jobs.filter(
    (job) => job.status === "closed"
  ).length;

  const recentUsers = [...users]
    .sort(
      (a, b) =>
        new Date(b.created_at) - new Date(a.created_at)
    )
    .slice(0, 5);

  const recentJobs = [...jobs]
    .sort(
      (a, b) =>
        new Date(b.created_at) - new Date(a.created_at)
    )
    .slice(0, 5);

  if (loading) {
    return (
      <>
        <Navbar />

        <div className="flex min-h-[60vh] items-center justify-center">
          <div className="text-center">
            <RefreshCw
              size={32}
              className="mx-auto animate-spin text-indigo-600"
            />

            <p className="mt-3 text-sm text-gray-500">
              Loading admin dashboard...
            </p>
          </div>
        </div>

        <Footer />
      </>
    );
  }

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-gray-50 px-4 py-8 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">

          {/* Header */}
          <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
            <div>
              <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-indigo-600">
                <ShieldCheck size={17} />
                ADMINISTRATION
              </div>

              <h1 className="text-3xl font-bold tracking-tight text-gray-900">
                Admin Dashboard
              </h1>

              <p className="mt-2 text-gray-500">
                Monitor users, job postings and platform activity.
              </p>
            </div>

            <button
              type="button"
              onClick={fetchDashboard}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-gray-300 bg-white px-4 py-2.5 text-sm font-semibold text-gray-700 transition hover:bg-gray-100"
            >
              <RefreshCw size={16} />
              Refresh dashboard
            </button>
          </div>

          {/* Error */}
          {error && (
            <div
              role="alert"
              className="mb-6 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700"
            >
              {error}
            </div>
          )}

          {/* User statistics */}
          <div className="mb-4">
            <h2 className="text-lg font-bold text-gray-900">
              User overview
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Registered accounts across the platform.
            </p>
          </div>

          <div className="mb-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              title="Total users"
              value={totalUsers}
              icon={Users}
              color="bg-indigo-100 text-indigo-600"
              description="All registered accounts"
            />

            <StatCard
              title="Candidates"
              value={totalCandidates}
              icon={UserCheck}
              color="bg-blue-100 text-blue-600"
              description="Registered job seekers"
            />

            <StatCard
              title="Employers"
              value={totalEmployers}
              icon={Building2}
              color="bg-purple-100 text-purple-600"
              description="Registered hiring companies"
            />

            <StatCard
              title="Active users"
              value={activeUsers}
              icon={CheckCircle2}
              color="bg-green-100 text-green-600"
              description={`${inactiveUsers} inactive accounts`}
            />
          </div>

          {/* Job statistics */}
          <div className="mb-4">
            <h2 className="text-lg font-bold text-gray-900">
              Job overview
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              Current job posting statistics.
            </p>
          </div>

          <div className="mb-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              title="Total jobs"
              value={totalJobs}
              icon={BriefcaseBusiness}
              color="bg-indigo-100 text-indigo-600"
              description="All job postings"
            />

            <StatCard
              title="Published jobs"
              value={publishedJobs}
              icon={CheckCircle2}
              color="bg-green-100 text-green-600"
              description="Visible to candidates"
            />

            <StatCard
              title="Draft jobs"
              value={draftJobs}
              icon={Clock3}
              color="bg-amber-100 text-amber-600"
              description="Not yet published"
            />

            <StatCard
              title="Closed jobs"
              value={closedJobs}
              icon={XCircle}
              color="bg-gray-100 text-gray-600"
              description="No longer accepting applications"
            />
          </div>

          {/* Quick actions */}
          <div className="mb-8 grid gap-5 md:grid-cols-2">
            <Link
              to="/admin/users"
              className="flex items-center justify-between rounded-2xl bg-indigo-600 p-6 text-white transition hover:bg-indigo-700"
            >
              <div>
                <h3 className="text-lg font-semibold">
                  Manage users
                </h3>

                <p className="mt-1 text-sm text-indigo-100">
                  Review accounts and manage access.
                </p>
              </div>

              <Users size={28} />
            </Link>

            <Link
              to="/admin/jobs"
              className="flex items-center justify-between rounded-2xl border border-gray-200 bg-white p-6 transition hover:border-indigo-300 hover:bg-indigo-50"
            >
              <div>
                <h3 className="text-lg font-semibold text-gray-900">
                  Moderate job postings
                </h3>

                <p className="mt-1 text-sm text-gray-500">
                  Review, publish and close job listings.
                </p>
              </div>

              <ArrowRight size={25} className="text-indigo-600" />
            </Link>
          </div>

          {/* Recent users */}
          <section className="mb-8 overflow-hidden rounded-2xl border border-gray-200 bg-white">
            <div className="flex items-center justify-between border-b border-gray-200 p-5">
              <div>
                <h2 className="font-bold text-gray-900">
                  Recently registered users
                </h2>

                <p className="mt-1 text-sm text-gray-500">
                  Latest five registered accounts.
                </p>
              </div>

              <Link
                to="/admin/users"
                className="text-sm font-semibold text-indigo-600 hover:text-indigo-700"
              >
                View all →
              </Link>
            </div>

            {recentUsers.length === 0 ? (
              <p className="p-8 text-center text-sm text-gray-500">
                No users found.
              </p>
            ) : (
              <div className="divide-y divide-gray-100">
                {recentUsers.map((user) => (
                  <div
                    key={user.id}
                    className="flex flex-col justify-between gap-3 p-5 sm:flex-row sm:items-center"
                  >
                    <div>
                      <p className="font-semibold text-gray-900">
                        {user.name}
                      </p>

                      <p className="mt-1 text-sm text-gray-500">
                        {user.email}
                      </p>

                      <p className="mt-1 text-xs capitalize text-gray-400">
                        {user.role} · Registered {formatDate(user.created_at)}
                      </p>
                    </div>

                    <div className="flex items-center gap-3">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-semibold ${
                          userStatusStyles[
                            user.is_active ? "active" : "inactive"
                          ]
                        }`}
                      >
                        {user.is_active ? "Active" : "Inactive"}
                      </span>

                      <Link
                        to="/admin/users"
                        className="text-sm font-semibold text-indigo-600 hover:text-indigo-700"
                      >
                        Manage
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>

          {/* Recent jobs */}
          <section className="overflow-hidden rounded-2xl border border-gray-200 bg-white">
            <div className="flex items-center justify-between border-b border-gray-200 p-5">
              <div>
                <h2 className="font-bold text-gray-900">
                  Recent job postings
                </h2>

                <p className="mt-1 text-sm text-gray-500">
                  Latest five job listings.
                </p>
              </div>

              <Link
                to="/admin/jobs"
                className="text-sm font-semibold text-indigo-600 hover:text-indigo-700"
              >
                View all →
              </Link>
            </div>

            {recentJobs.length === 0 ? (
              <p className="p-8 text-center text-sm text-gray-500">
                No job postings found.
              </p>
            ) : (
              <div className="divide-y divide-gray-100">
                {recentJobs.map((job) => (
                  <div
                    key={job.id}
                    className="flex flex-col justify-between gap-3 p-5 sm:flex-row sm:items-center"
                  >
                    <div>
                      <p className="font-semibold text-gray-900">
                        {job.title}
                      </p>

                      <p className="mt-1 text-sm text-gray-500">
                        {job.location || "Location not specified"}
                      </p>

                      <p className="mt-1 text-xs text-gray-400">
                        Posted {formatDate(job.created_at)}
                      </p>
                    </div>

                    <span
                      className={`w-fit rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                        jobStatusStyles[job.status] ||
                        "bg-gray-100 text-gray-700"
                      }`}
                    >
                      {job.status}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      </main>

      <Footer />
    </>
  );
}

export default AdminDashboard;
