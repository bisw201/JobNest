
import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowLeft,
  BriefcaseBusiness,
  CheckCircle2,
  Clock3,
  ExternalLink,
  FileText,
  LoaderCircle,
  MapPin,
  RefreshCw,
  Search,
  UserRound,
  XCircle,
} from "lucide-react";

import Navbar from "../../components/layout/Navbar";
import Footer from "../../components/layout/Footer";

import {
  getReceivedApplications,
  updateApplicationStatus,
} from "../../services/employerService";

const STATUS_OPTIONS = [
  "pending",
  "reviewing",
  "shortlisted",
  "accepted",
  "rejected",
];

const STATUS_STYLES = {
  pending: "bg-amber-50 text-amber-700 ring-amber-200",
  reviewing: "bg-blue-50 text-blue-700 ring-blue-200",
  shortlisted: "bg-violet-50 text-violet-700 ring-violet-200",
  accepted: "bg-green-50 text-green-700 ring-green-200",
  rejected: "bg-red-50 text-red-700 ring-red-200",
};

const formatDate = (dateValue) => {
  if (!dateValue) return "Date unavailable";

  return new Date(dateValue).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
};

const formatStatus = (status) => {
  if (!status) return "Unknown";

  return status.charAt(0).toUpperCase() + status.slice(1);
};

function ApplicantCard({
  application,
  onStatusChange,
  updatingId,
}) {
  const isUpdating = updatingId === application.id;

  return (
    <article className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm transition hover:shadow-md sm:p-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row">
        <div className="flex items-start gap-4">
          <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-indigo-100 text-indigo-700">
            <UserRound size={23} />
          </div>

          <div>
            <h3 className="text-lg font-semibold text-gray-900">
              {application.candidate_name || "Unnamed candidate"}
            </h3>

            <p className="mt-1 text-sm text-gray-600">
              {application.candidate_email || "Email unavailable"}
            </p>

            {application.candidate_headline && (
              <p className="mt-2 text-sm font-medium text-indigo-700">
                {application.candidate_headline}
              </p>
            )}
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <span
            className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ring-1 ${
              STATUS_STYLES[application.status] ||
              "bg-gray-100 text-gray-700 ring-gray-200"
            }`}
          >
            {formatStatus(application.status)}
          </span>

          <span className="text-xs text-gray-500">
            Applied {formatDate(application.applied_at)}
          </span>
        </div>
      </div>

      <div className="mt-5 grid gap-3 rounded-xl bg-gray-50 p-4 sm:grid-cols-2">
        <div className="flex items-center gap-2 text-sm text-gray-700">
          <BriefcaseBusiness size={16} className="text-gray-400" />
          <span>{application.job_title || "Job title unavailable"}</span>
        </div>

        <div className="flex items-center gap-2 text-sm text-gray-700">
          <MapPin size={16} className="text-gray-400" />
          <span>
            {application.candidate_location || "Location not provided"}
          </span>
        </div>

        <div className="flex items-center gap-2 text-sm text-gray-700">
          <Clock3 size={16} className="text-gray-400" />
          <span>
            {application.candidate_experience_years ?? "Not specified"}{" "}
            {application.candidate_experience_years === 1
              ? "year"
              : "years"}{" "}
            of experience
          </span>
        </div>

        <div className="flex items-center gap-2 text-sm text-gray-700">
          <FileText size={16} className="text-gray-400" />
          <span>Application #{application.id}</span>
        </div>
      </div>

      {application.candidate_skills?.length > 0 && (
        <div className="mt-5">
          <h4 className="mb-2 text-sm font-semibold text-gray-800">
            Skills
          </h4>

          <div className="flex flex-wrap gap-2">
            {application.candidate_skills.map((skill, index) => (
              <span
                key={`${skill}-${index}`}
                className="rounded-lg bg-indigo-50 px-3 py-1 text-xs font-medium text-indigo-700"
              >
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

      {application.candidate_bio && (
        <div className="mt-5">
          <h4 className="mb-2 text-sm font-semibold text-gray-800">
            Candidate profile
          </h4>

          <p className="whitespace-pre-line text-sm leading-6 text-gray-600">
            {application.candidate_bio}
          </p>
        </div>
      )}

      {application.cover_letter && (
        <div className="mt-5 rounded-xl border border-gray-200 p-4">
          <h4 className="mb-2 text-sm font-semibold text-gray-800">
            Cover letter
          </h4>

          <p className="whitespace-pre-line text-sm leading-6 text-gray-600">
            {application.cover_letter}
          </p>
        </div>
      )}

      <div className="mt-5 flex flex-wrap gap-3">
        {(application.resume_url ||
          application.candidate_resume_url) && (
          <a
            href={
              application.resume_url ||
              application.candidate_resume_url
            }
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-indigo-700"
          >
            <FileText size={16} />
            View Resume
            <ExternalLink size={14} />
          </a>
        )}

        {application.candidate_linkedin_url && (
            <a
                href={application.candidate_linkedin_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-lg border border-gray-200 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50"
            >
                LinkedIn
                <ExternalLink size={13} />
            </a>
        )}

        {application.candidate_github_url && (
            <a
                href={application.candidate_github_url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-lg border border-gray-200 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50"
            >
                GitHub
                <ExternalLink size={13} />
            </a>
        )}

        {application.candidate_portfolio_url && (
          <a
            href={application.candidate_portfolio_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 rounded-lg border border-gray-200 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50"
          >
            Portfolio
            <ExternalLink size={13} />
          </a>
        )}
      </div>

      <div className="mt-6 flex flex-col gap-3 border-t border-gray-100 pt-5 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <label
            htmlFor={`status-${application.id}`}
            className="mb-1 block text-xs font-semibold text-gray-500"
          >
            UPDATE APPLICATION STATUS
          </label>

          <select
            id={`status-${application.id}`}
            value={application.status}
            disabled={isUpdating}
            onChange={(event) =>
              onStatusChange(application.id, event.target.value)
            }
            className="w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100 disabled:cursor-not-allowed disabled:opacity-60 sm:w-52"
          >
            {STATUS_OPTIONS.map((option) => (
              <option key={option} value={option}>
                {formatStatus(option)}
              </option>
            ))}
          </select>
        </div>

        {isUpdating && (
          <p className="flex items-center gap-2 text-sm text-indigo-600">
            <LoaderCircle size={16} className="animate-spin" />
            Updating status...
          </p>
        )}
      </div>
    </article>
  );
}

function EmployerApplicants() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [updatingId, setUpdatingId] = useState(null);
  const [searchTerm, setSearchTerm] = useState("");
  const [selectedStatus, setSelectedStatus] = useState("all");
  const [error, setError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  const fetchApplications = useCallback(async () => {
    try {
      setError("");
      const data = await getReceivedApplications();

      setApplications(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load received applications."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchApplications();
  }, [fetchApplications]);

  const handleStatusChange = async (applicationId, newStatus) => {
    const previousApplication = applications.find(
      (application) => application.id === applicationId
    );

    if (!previousApplication) return;

    if (previousApplication.status === newStatus) return;

    try {
      setUpdatingId(applicationId);
      setError("");
      setSuccessMessage("");

      await updateApplicationStatus(applicationId, newStatus);

      setApplications((currentApplications) =>
        currentApplications.map((application) =>
          application.id === applicationId
            ? { ...application, status: newStatus }
            : application
        )
      );

      setSuccessMessage(
        `Application status updated to ${formatStatus(newStatus)}.`
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to update application status."
      );
    } finally {
      setUpdatingId(null);
    }
  };

  const filteredApplications = useMemo(() => {
    const normalizedSearch = searchTerm.trim().toLowerCase();

    return applications.filter((application) => {
      const matchesStatus =
        selectedStatus === "all" ||
        application.status === selectedStatus;

      const matchesSearch =
        !normalizedSearch ||
        [
          application.candidate_name,
          application.candidate_email,
          application.job_title,
          application.candidate_headline,
        ]
          .filter(Boolean)
          .some((value) =>
            value.toLowerCase().includes(normalizedSearch)
          );

      return matchesStatus && matchesSearch;
    });
  }, [applications, searchTerm, selectedStatus]);

  const statusCounts = useMemo(() => {
    return {
      all: applications.length,
      pending: applications.filter(
        (item) => item.status === "pending"
      ).length,
      reviewing: applications.filter(
        (item) => item.status === "reviewing"
      ).length,
      shortlisted: applications.filter(
        (item) => item.status === "shortlisted"
      ).length,
      accepted: applications.filter(
        (item) => item.status === "accepted"
      ).length,
      rejected: applications.filter(
        (item) => item.status === "rejected"
      ).length,
    };
  }, [applications]);

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-gray-50 px-4 py-10 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-6xl">
          <Link
            to="/employer/dashboard"
            className="mb-6 inline-flex items-center gap-2 text-sm font-medium text-gray-600 hover:text-indigo-600"
          >
            <ArrowLeft size={16} />
            Back to Dashboard
          </Link>

          <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
            <div>
              <p className="mb-2 text-sm font-semibold text-indigo-600">
                EMPLOYER WORKSPACE
              </p>

              <h1 className="text-3xl font-bold tracking-tight text-gray-900">
                Applicants
              </h1>

              <p className="mt-2 text-gray-600">
                Review candidates and manage your job applications.
              </p>
            </div>

            <button
              type="button"
              onClick={() => {
                setLoading(true);
                fetchApplications();
              }}
              disabled={loading}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-gray-300 bg-white px-4 py-2.5 text-sm font-semibold text-gray-700 transition hover:bg-gray-100 disabled:opacity-60"
            >
              <RefreshCw size={16} />
              Refresh
            </button>
          </div>

          {error && (
            <div
              role="alert"
              className="mb-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
            >
              {error}
            </div>
          )}

          {successMessage && (
            <div
              role="status"
              className="mb-5 rounded-xl border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700"
            >
              {successMessage}
            </div>
          )}

          <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
            {[
              {
                label: "All",
                value: statusCounts.all,
                key: "all",
              },
              {
                label: "Pending",
                value: statusCounts.pending,
                key: "pending",
              },
              {
                label: "Reviewing",
                value: statusCounts.reviewing,
                key: "reviewing",
              },
              {
                label: "Shortlisted",
                value: statusCounts.shortlisted,
                key: "shortlisted",
              },
              {
                label: "Accepted",
                value: statusCounts.accepted,
                key: "accepted",
              },
              {
                label: "Rejected",
                value: statusCounts.rejected,
                key: "rejected",
              },
            ].map((item) => (
              <button
                key={item.key}
                type="button"
                onClick={() => setSelectedStatus(item.key)}
                className={`rounded-xl border p-4 text-left transition ${
                  selectedStatus === item.key
                    ? "border-indigo-500 bg-indigo-50 ring-2 ring-indigo-100"
                    : "border-gray-200 bg-white hover:border-gray-300"
                }`}
              >
                <p className="text-xs font-medium text-gray-500">
                  {item.label}
                </p>

                <p className="mt-1 text-2xl font-bold text-gray-900">
                  {item.value}
                </p>
              </button>
            ))}
          </div>

          <div className="mb-6 rounded-2xl border border-gray-200 bg-white p-4">
            <div className="relative">
              <Search
                size={18}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
              />

              <input
                type="search"
                value={searchTerm}
                onChange={(event) => setSearchTerm(event.target.value)}
                placeholder="Search by candidate, email or job title..."
                className="w-full rounded-xl border border-gray-300 py-3 pl-10 pr-4 text-sm outline-none transition focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </div>
          </div>

          {loading ? (
            <div className="flex min-h-64 items-center justify-center">
              <div className="text-center">
                <LoaderCircle
                  size={32}
                  className="mx-auto animate-spin text-indigo-600"
                />

                <p className="mt-3 text-sm text-gray-500">
                  Loading applications...
                </p>
              </div>
            </div>
          ) : filteredApplications.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-gray-300 bg-white px-6 py-16 text-center">
              {applications.length === 0 ? (
                <>
                  <BriefcaseBusiness
                    size={36}
                    className="mx-auto text-gray-400"
                  />

                  <h2 className="mt-4 text-lg font-semibold text-gray-900">
                    No applications received yet
                  </h2>

                  <p className="mt-2 text-sm text-gray-500">
                    Applications submitted to your published jobs will
                    appear here.
                  </p>
                </>
              ) : (
                <>
                  <Search
                    size={36}
                    className="mx-auto text-gray-400"
                  />

                  <h2 className="mt-4 text-lg font-semibold text-gray-900">
                    No matching applicants
                  </h2>

                  <p className="mt-2 text-sm text-gray-500">
                    Try changing your search or status filter.
                  </p>

                  <button
                    type="button"
                    onClick={() => {
                      setSearchTerm("");
                      setSelectedStatus("all");
                    }}
                    className="mt-4 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
                  >
                    Clear filters
                  </button>
                </>
              )}
            </div>
          ) : (
            <div className="space-y-5">
              <p className="text-sm text-gray-500">
                Showing {filteredApplications.length} of{" "}
                {applications.length} applications
              </p>

              {filteredApplications.map((application) => (
                <ApplicantCard
                  key={application.id}
                  application={application}
                  onStatusChange={handleStatusChange}
                  updatingId={updatingId}
                />
              ))}
            </div>
          )}
        </div>
      </main>

      <Footer />
    </>
  );
}

export default EmployerApplicants;
