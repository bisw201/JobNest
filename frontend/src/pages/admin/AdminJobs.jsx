
import { useCallback, useEffect, useMemo, useState } from "react";
import Navbar from "../../components/layout/Navbar";
import Footer from "../../components/layout/Footer";
import {
  getAllAdminJobs,
  moderateJob,
  deleteAdminJob,
} from "../../services/adminService";

function StatusBadge({ status }) {
  const styles = {
    draft: "bg-gray-100 text-gray-700",
    published: "bg-green-100 text-green-700",
    closed: "bg-red-100 text-red-700",
  };

  return (
    <span
      className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${
        styles[status] || "bg-gray-100 text-gray-700"
      }`}
    >
      {status?.replace("_", " ") || "Unknown"}
    </span>
  );
}

function AdminJobs() {
  const [jobs, setJobs] = useState([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionLoading, setActionLoading] = useState(null);

  const fetchJobs = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getAllAdminJobs();

      if (!Array.isArray(data)) {
        throw new Error("Unexpected response received from the server.");
      }

      setJobs(data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          err.message ||
          "Failed to fetch jobs."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  const filteredJobs = useMemo(() => {
    const query = search.trim().toLowerCase();

    return jobs.filter((job) => {
      const matchesSearch =
        !query ||
        job.title?.toLowerCase().includes(query) ||
        job.location?.toLowerCase().includes(query) ||
        String(job.employer_id).includes(query) ||
        job.job_type?.toLowerCase().includes(query);

      const matchesStatus =
        statusFilter === "all" || job.status === statusFilter;

      return matchesSearch && matchesStatus;
    });
  }, [jobs, search, statusFilter]);

  const handleStatusChange = async (job) => {
    const nextStatus = {
      draft: "published",
      published: "closed",
      closed: "published",
    }[job.status];

    if (!nextStatus) {
      return;
    }

    const confirmed = window.confirm(
      `Are you sure you want to ${
        nextStatus === "published" ? "publish" : "close"
      } "${job.title}"?`
    );

    if (!confirmed) return;

    try {
      setActionLoading(job.id);
      setError("");

      await moderateJob(job.id, nextStatus);

      setJobs((previousJobs) =>
        previousJobs.map((item) =>
          item.id === job.id
            ? { ...item, status: nextStatus }
            : item
        )
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Failed to update job status."
      );
    } finally {
      setActionLoading(null);
    }
  };

  const handleDelete = async (job) => {
    const confirmed = window.confirm(
      `Are you sure you want to permanently delete "${job.title}"? This action cannot be undone.`
    );

    if (!confirmed) return;

    try {
      setActionLoading(job.id);
      setError("");

      await deleteAdminJob(job.id);

      setJobs((previousJobs) =>
        previousJobs.filter((item) => item.id !== job.id)
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Failed to delete job."
      );
    } finally {
      setActionLoading(null);
    }
  };

  const counts = useMemo(
    () => ({
      total: jobs.length,
      draft: jobs.filter((job) => job.status === "draft").length,
      published: jobs.filter((job) => job.status === "published").length,
      closed: jobs.filter((job) => job.status === "closed").length,
    }),
    [jobs]
  );

  const getActionLabel = (status) => {
    if (status === "draft") return "Publish";
    if (status === "published") return "Close";
    if (status === "closed") return "Reopen";
    return "Unavailable";
  };

  if (loading) {
    return (
      <>
        <Navbar />
        <main className="flex min-h-screen items-center justify-center">
          <p className="text-gray-600">Loading job postings...</p>
        </main>
        <Footer />
      </>
    );
  }

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-gray-50 px-4 py-10 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          {/* Header */}
          <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
            <div>
              <p className="mb-2 text-sm font-semibold text-indigo-600">
                ADMINISTRATION
              </p>
              <h1 className="text-3xl font-bold text-gray-900">
                Job Moderation
              </h1>
              <p className="mt-2 text-gray-600">
                Review and manage job postings across JobNest.
              </p>
            </div>

            <button
              onClick={fetchJobs}
              className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-semibold text-gray-700 transition hover:bg-gray-100"
            >
              Refresh Jobs
            </button>
          </div>

          {/* Error */}
          {error && (
            <div
              role="alert"
              className="mb-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700"
            >
              {error}
            </div>
          )}

          {/* Statistics */}
          <div className="mb-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {[
              {
                label: "Total Jobs",
                value: counts.total,
                color: "text-gray-900",
              },
              {
                label: "Draft Jobs",
                value: counts.draft,
                color: "text-gray-600",
              },
              {
                label: "Published Jobs",
                value: counts.published,
                color: "text-green-600",
              },
              {
                label: "Closed Jobs",
                value: counts.closed,
                color: "text-red-600",
              },
            ].map((item) => (
              <div
                key={item.label}
                className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm"
              >
                <p className="text-sm text-gray-500">{item.label}</p>
                <p className={`mt-2 text-3xl font-bold ${item.color}`}>
                  {item.value}
                </p>
              </div>
            ))}
          </div>

          {/* Search and Filters */}
          <div className="mb-6 rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
            <div className="grid gap-4 md:grid-cols-2">
              <div>
                <label
                  htmlFor="job-search"
                  className="mb-2 block text-sm font-medium text-gray-700"
                >
                  Search jobs
                </label>
                <input
                  id="job-search"
                  type="text"
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                  placeholder="Search title, location, job type or employer ID..."
                  className="w-full rounded-lg border border-gray-300 px-4 py-2.5 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
                />
              </div>

              <div>
                <label
                  htmlFor="status-filter"
                  className="mb-2 block text-sm font-medium text-gray-700"
                >
                  Filter by status
                </label>
                <select
                  id="status-filter"
                  value={statusFilter}
                  onChange={(event) => setStatusFilter(event.target.value)}
                  className="w-full rounded-lg border border-gray-300 bg-white px-4 py-2.5 outline-none focus:border-indigo-500"
                >
                  <option value="all">All statuses</option>
                  <option value="draft">Draft</option>
                  <option value="published">Published</option>
                  <option value="closed">Closed</option>
                </select>
              </div>
            </div>
          </div>

          {/* Jobs Table */}
          <div className="overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm">
            <div className="flex items-center justify-between border-b border-gray-200 px-5 py-4">
              <h2 className="font-semibold text-gray-900">
                All Job Postings
              </h2>
              <span className="text-sm text-gray-500">
                {filteredJobs.length} result(s)
              </span>
            </div>

            {filteredJobs.length === 0 ? (
              <div className="px-5 py-16 text-center">
                <h3 className="text-lg font-semibold text-gray-800">
                  No jobs found
                </h3>
                <p className="mt-2 text-sm text-gray-500">
                  Try changing your search or status filter.
                </p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full min-w-[900px] text-left text-sm">
                  <thead className="bg-gray-50 text-xs uppercase text-gray-500">
                    <tr>
                      <th className="px-5 py-4">Job</th>
                      <th className="px-5 py-4">Employer ID</th>
                      <th className="px-5 py-4">Job Type</th>
                      <th className="px-5 py-4">Location</th>
                      <th className="px-5 py-4">Status</th>
                      <th className="px-5 py-4">Actions</th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-gray-100">
                    {filteredJobs.map((job) => (
                      <tr key={job.id} className="hover:bg-gray-50">
                        <td className="px-5 py-4">
                          <p className="font-semibold text-gray-900">
                            {job.title}
                          </p>
                          <p className="mt-1 text-xs text-gray-500">
                            Job ID: {job.id}
                          </p>
                        </td>

                        <td className="px-5 py-4 text-gray-600">
                          {job.employer_id}
                        </td>

                        <td className="px-5 py-4 capitalize text-gray-600">
                          {job.job_type?.replaceAll("_", " ") || "N/A"}
                        </td>

                        <td className="px-5 py-4 text-gray-600">
                          {job.location || "Not specified"}
                        </td>

                        <td className="px-5 py-4">
                          <StatusBadge status={job.status} />
                        </td>

                        <td className="px-5 py-4">
                          <div className="flex items-center gap-2">
                            <button
                              disabled={actionLoading === job.id}
                              onClick={() => handleStatusChange(job)}
                              className="rounded-lg bg-indigo-50 px-3 py-2 text-xs font-semibold text-indigo-700 transition hover:bg-indigo-100 disabled:cursor-not-allowed disabled:opacity-50"
                            >
                              {actionLoading === job.id
                                ? "Processing..."
                                : getActionLabel(job.status)}
                            </button>

                            <button
                              disabled={actionLoading === job.id}
                              onClick={() => handleDelete(job)}
                              className="rounded-lg bg-red-50 px-3 py-2 text-xs font-semibold text-red-700 transition hover:bg-red-100 disabled:cursor-not-allowed disabled:opacity-50"
                            >
                              Delete
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </main>

      <Footer />
    </>
  );
}

export default AdminJobs;
