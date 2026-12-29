
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  BriefcaseBusiness,
  Building2,
  CheckCircle2,
  Clock3,
  Plus,
  RefreshCw,
  Users,
  XCircle,
  ArrowRight,
  MapPin,
  CalendarDays,
} from "lucide-react";

import {
  getMyEmployerProfile,
  getMyJobs,
} from "../../services/employerService";

const formatDate = (value) => {
  if (!value) return "Not specified";

  return new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
};

const statusStyles = {
  draft: "bg-amber-100 text-amber-700",
  published: "bg-green-100 text-green-700",
  closed: "bg-gray-100 text-gray-700",
};

function StatCard({ title, value, icon: Icon, color }) {
  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-gray-500">{title}</p>
        <div className={`rounded-lg p-3 ${color}`}>
          <Icon size={21} />
        </div>
      </div>

      <p className="mt-4 text-3xl font-bold text-gray-900">
        {value}
      </p>
    </div>
  );
}

function EmployerDashboard() {
  const [profile, setProfile] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [profileMissing, setProfileMissing] = useState(false);
  const [error, setError] = useState("");

  const fetchDashboard = useCallback(async () => {
    setLoading(true);
    setError("");

    const [profileResult, jobsResult] = await Promise.allSettled([
      getMyEmployerProfile(),
      getMyJobs(),
    ]);

    if (profileResult.status === "fulfilled") {
      setProfile(profileResult.value);
      setProfileMissing(false);
    } else if (
      profileResult.reason?.response?.status === 404
    ) {
      setProfile(null);
      setProfileMissing(true);
    } else {
      setError(
        profileResult.reason?.response?.data?.detail ||
          "Unable to load company profile."
      );
    }

    if (jobsResult.status === "fulfilled") {
      setJobs(Array.isArray(jobsResult.value) ? jobsResult.value : []);
    } else {
      setError(
        jobsResult.reason?.response?.data?.detail ||
          "Unable to load your job postings."
      );
    }

    setLoading(false);
  }, []);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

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

  const recentJobs = [...jobs]
    .sort(
      (a, b) =>
        new Date(b.created_at) - new Date(a.created_at)
    )
    .slice(0, 5);

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="text-center">
          <RefreshCw
            className="mx-auto animate-spin text-blue-600"
            size={32}
          />
          <p className="mt-3 text-gray-500">
            Loading employer dashboard...
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl">
        {/* Header */}
        <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <p className="text-sm font-medium text-blue-600">
              EMPLOYER WORKSPACE
            </p>

            <h1 className="mt-2 text-3xl font-bold text-gray-900">
              Dashboard
            </h1>

            <p className="mt-2 text-gray-500">
              Manage your company profile and job postings.
            </p>
          </div>

          <button
            onClick={fetchDashboard}
            className="inline-flex items-center justify-center gap-2 rounded-lg border border-gray-300 bg-white px-4 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-100"
          >
            <RefreshCw size={17} />
            Refresh
          </button>
        </div>

        {/* Error */}
        {error && (
          <div className="mb-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Missing profile */}
        {profileMissing && (
          <div className="mb-8 flex flex-col justify-between gap-4 rounded-xl border border-blue-200 bg-blue-50 p-6 sm:flex-row sm:items-center">
            <div className="flex gap-3">
              <Building2
                className="mt-1 shrink-0 text-blue-600"
                size={25}
              />

              <div>
                <h2 className="font-semibold text-gray-900">
                  Complete your company profile
                </h2>
                <p className="mt-1 text-sm text-gray-600">
                  Set up your company information before posting jobs.
                </p>
              </div>
            </div>

            <Link
              to="/employer/profile"
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
            >
              Set up profile
              <ArrowRight size={17} />
            </Link>
          </div>
        )}

        {/* Company information */}
        {profile && (
          <div className="mb-8 flex flex-col justify-between gap-4 rounded-xl border border-gray-200 bg-white p-6 sm:flex-row sm:items-center">
            <div className="flex items-center gap-4">
              {profile.logo_url ? (
                <img
                  src={profile.logo_url}
                  alt={`${profile.company_name} logo`}
                  className="h-16 w-16 rounded-xl border border-gray-200 object-cover"
                />
              ) : (
                <div className="flex h-16 w-16 items-center justify-center rounded-xl bg-blue-100 text-blue-600">
                  <Building2 size={30} />
                </div>
              )}

              <div>
                <h2 className="text-xl font-bold text-gray-900">
                  {profile.company_name}
                </h2>

                <p className="mt-1 text-sm text-gray-500">
                  {profile.industry || "Industry not specified"}
                  {profile.location
                    ? ` • ${profile.location}`
                    : ""}
                </p>
              </div>
            </div>

            <Link
              to="/employer/profile"
              className="text-sm font-semibold text-blue-600 hover:text-blue-700"
            >
              Manage company profile →
            </Link>
          </div>
        )}

        {/* Statistics */}
        <div className="mb-8 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard
            title="Total Jobs"
            value={totalJobs}
            icon={BriefcaseBusiness}
            color="bg-blue-100 text-blue-600"
          />

          <StatCard
            title="Published Jobs"
            value={publishedJobs}
            icon={CheckCircle2}
            color="bg-green-100 text-green-600"
          />

          <StatCard
            title="Draft Jobs"
            value={draftJobs}
            icon={Clock3}
            color="bg-amber-100 text-amber-600"
          />

          <StatCard
            title="Closed Jobs"
            value={closedJobs}
            icon={XCircle}
            color="bg-gray-100 text-gray-600"
          />
        </div>

        {/* Quick actions */}
        <div className="mb-8 grid grid-cols-1 gap-5 md:grid-cols-2">
          <Link
            to="/employer/jobs/create"
            className="flex items-center justify-between rounded-xl bg-blue-600 p-6 text-white transition hover:bg-blue-700"
          >
            <div>
              <h3 className="text-lg font-semibold">
                Create a new job
              </h3>
              <p className="mt-1 text-sm text-blue-100">
                Find the right candidates for your company.
              </p>
            </div>

            <Plus size={28} />
          </Link>

          <Link
            to="/employer/jobs"
            className="flex items-center justify-between rounded-xl border border-gray-200 bg-white p-6 transition hover:border-blue-300 hover:bg-blue-50"
          >
            <div>
              <h3 className="text-lg font-semibold text-gray-900">
                Manage job postings
              </h3>
              <p className="mt-1 text-sm text-gray-500">
                Edit, publish and close your job listings.
              </p>
            </div>

            <ArrowRight size={24} className="text-blue-600" />
          </Link>
        </div>

        {/* Recent jobs */}
        <div className="overflow-hidden rounded-xl border border-gray-200 bg-white">
          <div className="flex flex-col justify-between gap-3 border-b border-gray-200 p-5 sm:flex-row sm:items-center">
            <div>
              <h2 className="text-lg font-bold text-gray-900">
                Recent job postings
              </h2>
              <p className="mt-1 text-sm text-gray-500">
                Your latest job listings.
              </p>
            </div>

            <Link
              to="/employer/jobs"
              className="text-sm font-semibold text-blue-600 hover:text-blue-700"
            >
              View all jobs →
            </Link>
          </div>

          {recentJobs.length === 0 ? (
            <div className="px-6 py-12 text-center">
              <BriefcaseBusiness
                size={36}
                className="mx-auto text-gray-300"
              />

              <h3 className="mt-4 font-semibold text-gray-800">
                No job postings yet
              </h3>

              <p className="mt-2 text-sm text-gray-500">
                Create your first job posting to get started.
              </p>

              <Link
                to="/employer/jobs/create"
                className="mt-5 inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
              >
                <Plus size={17} />
                Create job
              </Link>
            </div>
          ) : (
            <div className="divide-y divide-gray-100">
              {recentJobs.map((job) => (
                <div
                  key={job.id}
                  className="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center"
                >
                  <div>
                    <h3 className="font-semibold text-gray-900">
                      {job.title}
                    </h3>

                    <div className="mt-2 flex flex-wrap gap-4 text-sm text-gray-500">
                      {job.location && (
                        <span className="flex items-center gap-1">
                          <MapPin size={15} />
                          {job.location}
                        </span>
                      )}

                      <span className="flex items-center gap-1">
                        <CalendarDays size={15} />
                        {formatDate(job.created_at)}
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <span
                      className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                        statusStyles[job.status] ||
                        "bg-gray-100 text-gray-700"
                      }`}
                    >
                      {job.status}
                    </span>

                    <Link
                      to={`/employer/jobs/${job.id}/edit`}
                      className="text-sm font-semibold text-blue-600 hover:text-blue-700"
                    >
                      Manage
                    </Link>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Applicants shortcut */}
        <div className="mt-6 flex items-center justify-between rounded-xl border border-gray-200 bg-white p-5">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-purple-100 p-3 text-purple-600">
              <Users size={22} />
            </div>

            <div>
              <h3 className="font-semibold text-gray-900">
                Manage applicants
              </h3>
              <p className="text-sm text-gray-500">
                Review applications received for your jobs.
              </p>
            </div>
          </div>

          <Link
            to="/employer/applicants"
            className="text-sm font-semibold text-blue-600 hover:text-blue-700"
          >
            View applicants →
          </Link>
        </div>
      </div>
    </div>
  );
}

export default EmployerDashboard;
