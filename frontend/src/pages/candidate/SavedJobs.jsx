
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Bookmark, Trash2 } from "lucide-react";

import { getSavedJobs, removeSavedJob } from "../../services/savedJobService";
import { getJobById } from "../../services/jobService";
import { formatSalary } from "../../components/jobs/JobCard";

function SavedJobs() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [removingId, setRemovingId] = useState(null);
  const [error, setError] = useState("");

  const loadSavedJobs = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const savedItems = await getSavedJobs();

      const results = await Promise.all(
        savedItems.map(async (savedItem) => {
          try {
            const job = await getJobById(savedItem.job_id);
            return { ...savedItem, job };
          } catch {
            return { ...savedItem, job: null };
          }
        })
      );

      setJobs(results);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to load saved jobs."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSavedJobs();
  }, [loadSavedJobs]);

  const handleRemove = async (jobId) => {
    setRemovingId(jobId);
    setError("");

    try {
      await removeSavedJob(jobId);
      setJobs((previous) =>
        previous.filter((item) => item.job_id !== jobId)
      );
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to remove saved job."
      );
    } finally {
      setRemovingId(null);
    }
  };

  if (loading) {
    return <p className="py-16 text-center text-gray-500">Loading saved jobs...</p>;
  }

  return (
    <main className="min-h-screen bg-gray-50 px-4 py-10">
      <div className="mx-auto max-w-5xl">
        <div className="mb-8 flex items-center gap-3">
          <Bookmark className="h-7 w-7 text-blue-600" />
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Saved Jobs</h1>
            <p className="mt-1 text-gray-600">
              Opportunities you have bookmarked.
            </p>
          </div>
        </div>

        {error && (
          <p className="mb-5 rounded-lg bg-red-50 p-4 text-red-700">
            {error}
          </p>
        )}

        {jobs.length === 0 && !error && (
          <div className="rounded-xl border bg-white p-10 text-center">
            <h2 className="text-xl font-semibold">No saved jobs yet</h2>
            <p className="mt-2 text-gray-500">
              Bookmark jobs you want to revisit later.
            </p>
            <Link
              to="/jobs"
              className="mt-5 inline-block rounded-lg bg-blue-600 px-5 py-3 font-medium text-white hover:bg-blue-700"
            >
              Browse Jobs
            </Link>
          </div>
        )}

        <div className="space-y-4">
          {jobs.map((item) => (
            <article
              key={item.id}
              className="flex flex-col justify-between gap-4 rounded-xl border bg-white p-5 shadow-sm sm:flex-row sm:items-center"
            >
              <div>
                <h2 className="text-lg font-semibold text-gray-900">
                  {item.job?.title || "Job no longer available"}
                </h2>
                <p className="mt-1 text-sm text-gray-500">
                  {item.job?.location || "Location not available"}
                </p>
                {item.job && (
                  <p className="mt-2 text-sm font-medium text-gray-700">
                    {formatSalary(item.job.salary_min, item.job.salary_max)}
                  </p>
                )}
                <p className="mt-2 text-xs text-gray-400">
                  Saved on: {new Date(item.saved_at).toLocaleDateString()}
                </p>
              </div>

              <div className="flex items-center gap-3">
                {item.job && (
                  <Link
                    to={`/jobs/${item.job_id}`}
                    className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
                  >
                    View Job
                  </Link>
                )}

                <button
                  onClick={() => handleRemove(item.job_id)}
                  disabled={removingId === item.job_id}
                  aria-label="Remove saved job"
                  className="rounded-lg border border-red-200 p-2 text-red-600 hover:bg-red-50 disabled:opacity-50"
                >
                  <Trash2 size={18} />
                </button>
              </div>
            </article>
          ))}
        </div>
      </div>
    </main>
  );
}

export default SavedJobs;
