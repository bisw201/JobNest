
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getMyApplications } from "../../services/applicationService";
import { getJobById } from "../../services/jobService";

const statusStyles = {
  pending: "bg-yellow-100 text-yellow-800",
  reviewing: "bg-blue-100 text-blue-800",
  shortlisted: "bg-green-100 text-green-800",
  rejected: "bg-red-100 text-red-800",
  accepted: "bg-emerald-100 text-emerald-800",
};

function MyApplications() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadApplications = async () => {
      try {
        const data = await getMyApplications();

        const results = await Promise.all(
          data.map(async (application) => {
            try {
              const job = await getJobById(application.job_id);
              return { ...application, job };
            } catch {
              return { ...application, job: null };
            }
          })
        );

        setApplications(results);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          "Unable to load your applications."
        );
      } finally {
        setLoading(false);
      }
    };

    loadApplications();
  }, []);

  if (loading) {
    return <p className="py-16 text-center text-gray-500">Loading applications...</p>;
  }

  return (
    <main className="min-h-screen bg-gray-50 px-4 py-10">
      <div className="mx-auto max-w-5xl">
        <h1 className="mb-2 text-3xl font-bold text-gray-900">
          My Applications
        </h1>
        <p className="mb-8 text-gray-600">
          Track the progress of your job applications.
        </p>

        {error && (
          <p className="rounded-lg bg-red-50 p-4 text-red-700">{error}</p>
        )}

        {!error && applications.length === 0 && (
          <div className="rounded-xl border bg-white p-10 text-center">
            <h2 className="text-xl font-semibold">No applications yet</h2>
            <p className="mt-2 text-gray-500">
              Find a job that interests you and submit your first application.
            </p>
            <Link
              to="/jobs"
              className="mt-5 inline-block rounded-lg bg-blue-600 px-5 py-3 font-medium text-white hover:bg-blue-700"
            >
              Explore Jobs
            </Link>
          </div>
        )}

        <div className="space-y-4">
          {applications.map((application) => (
            <article
              key={application.id}
              className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm"
            >
              <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
                <div>
                  <h2 className="text-lg font-semibold text-gray-900">
                    {application.job?.title || "Job no longer available"}
                  </h2>

                  <p className="mt-1 text-sm text-gray-500">
                    {application.job?.location || "Location not available"}
                  </p>

                  <p className="mt-2 text-sm text-gray-500">
                    Applied on:{" "}
                    {new Date(application.applied_at).toLocaleDateString()}
                  </p>
                </div>

                <span
                  className={`w-fit rounded-full px-3 py-1 text-sm font-medium capitalize ${
                    statusStyles[application.status] ||
                    "bg-gray-100 text-gray-700"
                  }`}
                >
                  {application.status}
                </span>
              </div>

              {application.job && (
                <Link
                  to={`/jobs/${application.job_id}`}
                  className="mt-4 inline-block text-sm font-medium text-blue-600 hover:underline"
                >
                  View Job
                </Link>
              )}
            </article>
          ))}
        </div>
      </div>
    </main>
  );
}

export default MyApplications;
