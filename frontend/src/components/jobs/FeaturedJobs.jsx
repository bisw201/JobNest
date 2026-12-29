
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { BriefcaseBusiness } from "lucide-react";

import { getJobs } from "../../services/jobService";
import JobCard from "./JobCard";

function FeaturedJobs() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    const fetchJobs = async () => {
      try {
        const data = await getJobs({
          page: 1,
          page_size: 3,
          sort_by: "newest",
        });

        if (active) {
          setJobs(data.items || []);
        }
      } catch (err) {
        console.error("Failed to fetch jobs:", err);

        if (active) {
          setError(
            err.response?.data?.detail ||
            "Unable to load jobs. Please try again later."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    fetchJobs();

    return () => {
      active = false;
    };
  }, []);

  return (
    <section className="bg-gray-50 py-20">
      <div className="mx-auto max-w-7xl px-6">
        <div className="mb-10 flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wider text-blue-600">
              Fresh opportunities
            </p>

            <h2 className="mt-2 text-3xl font-bold text-gray-900">
              Featured Jobs
            </h2>

            <p className="mt-2 text-gray-500">
              Explore opportunities that could be your next big move.
            </p>
          </div>

          <Link
            to="/jobs"
            className="font-semibold text-blue-600 hover:underline"
          >
            View all jobs →
          </Link>
        </div>

        {loading && (
          <p className="py-12 text-center text-gray-500">
            Loading jobs...
          </p>
        )}

        {!loading && error && (
          <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-center text-red-600">
            {error}
          </div>
        )}

        {!loading && !error && jobs.length === 0 && (
          <div className="rounded-xl border border-gray-200 bg-white p-10 text-center">
            <BriefcaseBusiness className="mx-auto h-10 w-10 text-gray-400" />
            <h3 className="mt-4 font-semibold text-gray-900">
              No jobs available yet
            </h3>
            <p className="mt-2 text-sm text-gray-500">
              Check back later for new opportunities.
            </p>
          </div>
        )}

        {!loading && !error && jobs.length > 0 && (
          <div className="grid gap-6 lg:grid-cols-3">
            {jobs.map((job) => (
              <JobCard key={job.id} job={job} />
            ))}
          </div>
        )}
      </div>
    </section>
  );
}

export default FeaturedJobs;
