
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowLeft,
  BriefcaseBusiness,
  CalendarDays,
  CheckCircle2,
  Clock3,
  Edit3,
  MapPin,
  Plus,
  RefreshCw,
  Trash2,
  X,
  XCircle,
} from "lucide-react";

import {
  getMyJobs,
  updateJob,
  deleteJob,
} from "../../services/employerService";

const filters = ["all", "draft", "published", "closed"];

const initialEditData = {
  title: "",
  description: "",
  requirements: "",
  location: "",
  job_type: "full_time",
  experience_level: "",
  salary_min: "",
  salary_max: "",
  application_deadline: "",
};

const statusStyles = {
  draft: "bg-amber-100 text-amber-700",
  published: "bg-green-100 text-green-700",
  closed: "bg-gray-100 text-gray-700",
};

const getErrorMessage = (error) => {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") return detail;

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(", ");
  }

  return "Something went wrong. Please try again.";
};

const formatDate = (value) => {
  if (!value) return "Not specified";

  return new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
};

const getEditData = (job) => ({
  title: job.title || "",
  description: job.description || "",
  requirements: job.requirements || "",
  location: job.location || "",
  job_type: job.job_type || "full_time",
  experience_level: job.experience_level || "",
  salary_min: job.salary_min ?? "",
  salary_max: job.salary_max ?? "",
  application_deadline: job.application_deadline
    ? job.application_deadline.slice(0, 10)
    : "",
});

function ManageJobs() {
  const [jobs, setJobs] = useState([]);
  const [activeFilter, setActiveFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [pageError, setPageError] = useState("");
  const [actionError, setActionError] = useState("");
  const [actionLoading, setActionLoading] = useState(null);
  const [editingJobId, setEditingJobId] = useState(null);
  const [editData, setEditData] = useState(initialEditData);

  const fetchJobs = useCallback(async () => {
    setLoading(true);
    setPageError("");

    try {
      const response = await getMyJobs();
      setJobs(Array.isArray(response) ? response : []);
    } catch (error) {
      setPageError(getErrorMessage(error));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  const filteredJobs =
    activeFilter === "all"
      ? jobs
      : jobs.filter((job) => job.status === activeFilter);

  const counts = {
    all: jobs.length,
    draft: jobs.filter((job) => job.status === "draft").length,
    published: jobs.filter((job) => job.status === "published").length,
    closed: jobs.filter((job) => job.status === "closed").length,
  };

  const handleEdit = (job) => {
    setEditingJobId(job.id);
    setEditData(getEditData(job));
    setActionError("");
  };

  const handleEditChange = (event) => {
    const { name, value } = event.target;

    setEditData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSaveEdit = async (event) => {
    event.preventDefault();

    const job = jobs.find((item) => item.id === editingJobId);
    if (!job) return;

    setActionError("");

    const payload = {};

    Object.entries(editData).forEach(([key, value]) => {
      if (key === "salary_min" || key === "salary_max") {
        payload[key] = value === "" ? null : Number(value);
      } else if (
        key === "requirements" ||
        key === "location" ||
        key === "experience_level" ||
        key === "application_deadline"
      ) {
        payload[key] = value || null;
      } else {
        payload[key] = value;
      }
    });

    setActionLoading(`edit-${editingJobId}`);

    try {
      await updateJob(editingJobId, payload);
      setEditingJobId(null);
      setEditData(initialEditData);
      await fetchJobs();
    } catch (error) {
      setActionError(getErrorMessage(error));
    } finally {
      setActionLoading(null);
    }
  };

  const handleStatusChange = async (job, newStatus) => {
    const action =
      newStatus === "published" ? "publish" : "close";

    const confirmed = window.confirm(
      `Are you sure you want to ${action} "${job.title}"?`
    );

    if (!confirmed) return;

    setActionError("");
    setActionLoading(`status-${job.id}`);

    try {
      await updateJob(job.id, { status: newStatus });
      await fetchJobs();
    } catch (error) {
      setActionError(getErrorMessage(error));
    } finally {
      setActionLoading(null);
    }
  };

  const handleDelete = async (job) => {
    const confirmed = window.confirm(
      `Delete "${job.title}" permanently? This action cannot be undone.`
    );

    if (!confirmed) return;

    setActionError("");
    setActionLoading(`delete-${job.id}`);

    try {
      await deleteJob(job.id);
      setJobs((previous) =>
        previous.filter((item) => item.id !== job.id)
      );
    } catch (error) {
      setActionError(getErrorMessage(error));
    } finally {
      setActionLoading(null);
    }
  };

  const isBusy = (jobId) =>
    actionLoading?.endsWith(String(jobId)) ?? false;

  return (
    <main className="min-h-screen bg-gray-50 px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl">
        {/* Header */}
        <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div>
            <Link
              to="/employer/dashboard"
              className="mb-4 inline-flex items-center gap-2 text-sm font-medium text-gray-500 hover:text-blue-600"
            >
              <ArrowLeft size={16} />
              Back to dashboard
            </Link>

            <h1 className="text-3xl font-bold text-gray-900">
              Manage Jobs
            </h1>

            <p className="mt-2 text-gray-500">
              Create, update and manage your job postings.
            </p>
          </div>

          <div className="flex flex-wrap gap-3">
            <button
              type="button"
              onClick={fetchJobs}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-lg border border-gray-300 bg-white px-4 py-2.5 text-sm font-semibold text-gray-700 hover:bg-gray-100 disabled:opacity-50"
            >
              <RefreshCw
                size={16}
                className={loading ? "animate-spin" : ""}
              />
              Refresh
            </button>

            <Link
              to="/employer/jobs/create"
              className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
            >
              <Plus size={17} />
              Create Job
            </Link>
          </div>
        </div>

        {/* Summary cards */}
        <div className="mb-8 grid grid-cols-2 gap-4 lg:grid-cols-4">
          {[
            {
              label: "Total Jobs",
              value: counts.all,
              icon: BriefcaseBusiness,
              color: "text-blue-600 bg-blue-100",
            },
            {
              label: "Published",
              value: counts.published,
              icon: CheckCircle2,
              color: "text-green-600 bg-green-100",
            },
            {
              label: "Drafts",
              value: counts.draft,
              icon: Clock3,
              color: "text-amber-600 bg-amber-100",
            },
            {
              label: "Closed",
              value: counts.closed,
              icon: XCircle,
              color: "text-gray-600 bg-gray-100",
            },
          ].map((item) => {
            const Icon = item.icon;

            return (
              <div
                key={item.label}
                className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm sm:p-5"
              >
                <div className="flex items-center justify-between gap-2">
                  <p className="text-sm text-gray-500">
                    {item.label}
                  </p>
                  <div className={`rounded-lg p-2 ${item.color}`}>
                    <Icon size={19} />
                  </div>
                </div>

                <p className="mt-3 text-2xl font-bold text-gray-900">
                  {item.value}
                </p>
              </div>
            );
          })}
        </div>

        {/* Filters */}
        <div className="mb-6 flex flex-wrap gap-2">
          {filters.map((filter) => (
            <button
              key={filter}
              type="button"
              onClick={() => setActiveFilter(filter)}
              className={`rounded-full px-4 py-2 text-sm font-semibold capitalize transition ${
                activeFilter === filter
                  ? "bg-blue-600 text-white"
                  : "border border-gray-200 bg-white text-gray-600 hover:bg-gray-100"
              }`}
            >
              {filter}
              <span className="ml-2 opacity-75">
                {counts[filter]}
              </span>
            </button>
          ))}
        </div>

        {pageError && (
          <div
            role="alert"
            className="mb-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700"
          >
            {pageError}
          </div>
        )}

        {actionError && (
          <div
            role="alert"
            className="mb-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700"
          >
            {actionError}
          </div>
        )}

        {/* Job list */}
        {loading ? (
          <div className="flex min-h-64 items-center justify-center rounded-xl border border-gray-200 bg-white">
            <div className="text-center">
              <RefreshCw
                size={30}
                className="mx-auto animate-spin text-blue-600"
              />
              <p className="mt-3 text-sm text-gray-500">
                Loading your job postings...
              </p>
            </div>
          </div>
        ) : filteredJobs.length === 0 ? (
          <div className="rounded-xl border border-gray-200 bg-white px-6 py-16 text-center">
            <BriefcaseBusiness
              size={42}
              className="mx-auto text-gray-300"
            />

            <h2 className="mt-4 text-lg font-semibold text-gray-900">
              {jobs.length === 0
                ? "You haven't posted any jobs yet"
                : `No ${activeFilter} jobs found`}
            </h2>

            <p className="mt-2 text-sm text-gray-500">
              {jobs.length === 0
                ? "Create your first job posting to start finding candidates."
                : "Try selecting another status filter."}
            </p>

            {jobs.length === 0 && (
              <Link
                to="/employer/jobs/create"
                className="mt-6 inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
              >
                <Plus size={17} />
                Create your first job
              </Link>
            )}
          </div>
        ) : (
          <div className="space-y-5">
            {filteredJobs.map((job) => {
              const busy = isBusy(job.id);
              const isEditing = editingJobId === job.id;

              return (
                <article
                  key={job.id}
                  className="overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm"
                >
                  <div className="p-5 sm:p-6">
                    <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-3">
                          <h2 className="text-lg font-bold text-gray-900">
                            {job.title}
                          </h2>

                          <span
                            className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                              statusStyles[job.status] ||
                              "bg-gray-100 text-gray-700"
                            }`}
                          >
                            {job.status}
                          </span>
                        </div>

                        <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-sm text-gray-500">
                          {job.location && (
                            <span className="flex items-center gap-1.5">
                              <MapPin size={15} />
                              {job.location}
                            </span>
                          )}

                          <span className="flex items-center gap-1.5">
                            <CalendarDays size={15} />
                            Posted {formatDate(job.created_at)}
                          </span>

                          <span className="capitalize">
                            {job.job_type?.replaceAll("_", " ")}
                          </span>
                        </div>
                      </div>

                      <div className="flex flex-wrap gap-2">
                        {!isEditing && (
                          <button
                            type="button"
                            onClick={() => handleEdit(job)}
                            disabled={busy || actionLoading !== null}
                            className="inline-flex items-center gap-2 rounded-lg border border-gray-300 px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
                          >
                            <Edit3 size={15} />
                            Edit
                          </button>
                        )}

                        <button
                          type="button"
                          onClick={() => handleDelete(job)}
                          disabled={busy || actionLoading !== null}
                          className="inline-flex items-center gap-2 rounded-lg border border-red-200 px-3 py-2 text-sm font-medium text-red-600 hover:bg-red-50 disabled:opacity-50"
                        >
                          <Trash2 size={15} />
                          Delete
                        </button>
                      </div>
                    </div>

                    {!isEditing && (
                      <div className="mt-5 flex flex-wrap gap-2 border-t border-gray-100 pt-4">
                        {job.status === "draft" && (
                          <button
                            type="button"
                            onClick={() =>
                              handleStatusChange(job, "published")
                            }
                            disabled={actionLoading !== null}
                            className="rounded-lg bg-green-600 px-4 py-2 text-sm font-semibold text-white hover:bg-green-700 disabled:opacity-50"
                          >
                            {actionLoading === `status-${job.id}`
                              ? "Updating..."
                              : "Publish Job"}
                          </button>
                        )}

                        {job.status === "published" && (
                          <button
                            type="button"
                            onClick={() =>
                              handleStatusChange(job, "closed")
                            }
                            disabled={actionLoading !== null}
                            className="rounded-lg border border-gray-300 px-4 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-50 disabled:opacity-50"
                          >
                            {actionLoading === `status-${job.id}`
                              ? "Updating..."
                              : "Close Job"}
                          </button>
                        )}

                        {job.status === "closed" && (
                          <button
                            type="button"
                            onClick={() =>
                              handleStatusChange(job, "published")
                            }
                            disabled={actionLoading !== null}
                            className="rounded-lg bg-green-600 px-4 py-2 text-sm font-semibold text-white hover:bg-green-700 disabled:opacity-50"
                          >
                            {actionLoading === `status-${job.id}`
                              ? "Updating..."
                              : "Republish Job"}
                          </button>
                        )}
                      </div>
                    )}

                    {/* Inline edit form */}
                    {isEditing && (
                      <form
                        onSubmit={handleSaveEdit}
                        className="mt-6 space-y-5 border-t border-gray-100 pt-6"
                      >
                        <h3 className="font-semibold text-gray-900">
                          Edit job details
                        </h3>

                        <div>
                          <label className="mb-2 block text-sm font-medium text-gray-700">
                            Job title *
                          </label>
                          <input
                            name="title"
                            value={editData.title}
                            onChange={handleEditChange}
                            required
                            minLength={3}
                            maxLength={200}
                            className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                          />
                        </div>

                        <div>
                          <label className="mb-2 block text-sm font-medium text-gray-700">
                            Description *
                          </label>
                          <textarea
                            name="description"
                            value={editData.description}
                            onChange={handleEditChange}
                            required
                            minLength={20}
                            rows={5}
                            className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                          />
                        </div>

                        <div>
                          <label className="mb-2 block text-sm font-medium text-gray-700">
                            Requirements
                          </label>
                          <textarea
                            name="requirements"
                            value={editData.requirements}
                            onChange={handleEditChange}
                            rows={3}
                            className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                          />
                        </div>

                        <div className="grid gap-5 sm:grid-cols-2">
                          <div>
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Location
                            </label>
                            <input
                              name="location"
                              value={editData.location}
                              onChange={handleEditChange}
                              maxLength={150}
                              className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                            />
                          </div>

                          <div>
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Job type *
                            </label>
                            <select
                              name="job_type"
                              value={editData.job_type}
                              onChange={handleEditChange}
                              required
                              className="w-full rounded-lg border border-gray-300 bg-white px-4 py-3 outline-none focus:border-blue-500"
                            >
                              <option value="full_time">Full time</option>
                              <option value="part_time">Part time</option>
                              <option value="contract">Contract</option>
                              <option value="internship">Internship</option>
                              <option value="remote">Remote</option>
                            </select>
                          </div>

                          <div>
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Experience level
                            </label>
                            <select
                              name="experience_level"
                              value={editData.experience_level}
                              onChange={handleEditChange}
                              className="w-full rounded-lg border border-gray-300 bg-white px-4 py-3 outline-none focus:border-blue-500"
                            >
                              <option value="">Not specified</option>
                              <option value="fresher">Fresher</option>
                              <option value="entry_level">Entry level</option>
                              <option value="mid_level">Mid level</option>
                              <option value="senior_level">Senior level</option>
                              <option value="executive">Executive</option>
                            </select>
                          </div>

                          <div>
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Application deadline
                            </label>
                            <input
                              type="date"
                              name="application_deadline"
                              value={editData.application_deadline}
                              onChange={handleEditChange}
                              min={new Date().toISOString().slice(0, 10)}
                              className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                            />
                          </div>

                          <div>
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Minimum salary
                            </label>
                            <input
                              type="number"
                              name="salary_min"
                              value={editData.salary_min}
                              onChange={handleEditChange}
                              min="0"
                              className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                            />
                          </div>

                          <div>
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Maximum salary
                            </label>
                            <input
                              type="number"
                              name="salary_max"
                              value={editData.salary_max}
                              onChange={handleEditChange}
                              min="0"
                              className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                            />
                          </div>
                        </div>

                        <div className="flex flex-wrap justify-end gap-3 border-t border-gray-100 pt-5">
                          <button
                            type="button"
                            onClick={() => {
                              setEditingJobId(null);
                              setActionError("");
                            }}
                            disabled={actionLoading !== null}
                            className="inline-flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2.5 text-sm font-semibold text-gray-700 hover:bg-gray-50"
                          >
                            <X size={16} />
                            Cancel
                          </button>

                          <button
                            type="submit"
                            disabled={actionLoading !== null}
                            className="rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
                          >
                            {actionLoading === `edit-${job.id}`
                              ? "Saving..."
                              : "Save changes"}
                          </button>
                        </div>
                      </form>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </div>
    </main>
  );
}

export default ManageJobs;
