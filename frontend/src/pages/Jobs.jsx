
import { useCallback, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Search, SlidersHorizontal, RefreshCcw } from "lucide-react";

import Navbar from "../components/layout/Navbar";
import Footer from "../components/layout/Footer";
import JobCard from "../components/jobs/JobCard";
import { getJobs } from "../services/jobService";

const initialFilters = {
  search: "",
  location: "",
  job_type: "",
  experience_level: "",
  salary_min: "",
  salary_max: "",
  sort_by: "newest",
};

function Jobs() {
  const [searchParams, setSearchParams] = useSearchParams();

  const [filters, setFilters] = useState(() => ({
    ...initialFilters,
    search: searchParams.get("search") || "",
    location: searchParams.get("location") || "",
  }));

  const [jobs, setJobs] = useState([]);
  const [pagination, setPagination] = useState({
    total: 0,
    page: 1,
    page_size: 9,
    total_pages: 0,
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchJobs = useCallback(async (params) => {
    try {
      setLoading(true);
      setError("");

      const data = await getJobs(params);

      setJobs(data.items || []);
      setPagination({
        total: data.total,
        page: data.page,
        page_size: data.page_size,
        total_pages: data.total_pages,
      });
    } catch (err) {
      console.error("Job fetching failed:", err);
      setError(
        err.response?.data?.detail ||
        "Unable to load jobs. Please try again."
      );
      setJobs([]);
    } finally {
      setLoading(false);
    }
  }, []);

  const applyFilters = (event, page = 1) => {
    event?.preventDefault();

    const params = {};

    Object.entries(filters).forEach(([key, value]) => {
      if (value !== "") params[key] = value;
    });

    params.page = page;
    params.page_size = 9;

    setSearchParams(
      Object.fromEntries(
        Object.entries(params).filter(
          ([key]) => key !== "page_size"
        )
      )
    );
  };

  useEffect(() => {
    const params = {
      page: Number(searchParams.get("page")) || 1,
      page_size: 9,
    };

    Object.keys(initialFilters).forEach((key) => {
      const value = searchParams.get(key);

      if (value !== null && value !== "") {
        params[key] = value;
      }
    });

    setFilters({
      ...initialFilters,
      ...Object.fromEntries(
        Object.keys(initialFilters).map((key) => [
          key,
          params[key] ?? "",
        ])
      ),
    });

    fetchJobs(params);
  }, [searchParams, fetchJobs]);

  const updateFilter = (event) => {
    const { name, value } = event.target;

    setFilters((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const clearFilters = () => {
    setFilters(initialFilters);
    setSearchParams({});
  };

  const changePage = (page) => {
    const params = {};

    Object.entries(filters).forEach(([key, value]) => {
      if (value !== "") params[key] = value;
    });

    params.page = page;
    params.page_size = 9;

    setSearchParams(
      Object.fromEntries(
        Object.entries(params).filter(
          ([key]) => key !== "page_size"
        )
      )
    );
  };

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-gray-50">
        <section className="bg-white py-12">
          <div className="mx-auto max-w-7xl px-6">
            <p className="text-sm font-semibold uppercase tracking-wider text-blue-600">
              Explore opportunities
            </p>

            <h1 className="mt-2 text-4xl font-bold text-gray-900">
              Find your next job
            </h1>

            <p className="mt-3 text-gray-500">
              Discover opportunities that match your skills and ambitions.
            </p>
          </div>
        </section>

        <section className="mx-auto grid max-w-7xl gap-8 px-6 py-12 lg:grid-cols-[280px_1fr]">
          <aside className="h-fit rounded-2xl border border-gray-200 bg-white p-6">
            <div className="mb-6 flex items-center gap-2">
              <SlidersHorizontal className="text-blue-600" />
              <h2 className="text-lg font-bold text-gray-900">
                Filters
              </h2>
            </div>

            <form onSubmit={(event) => applyFilters(event)}>
              <div className="space-y-5">
                <div>
                  <label className="mb-2 block text-sm font-medium text-gray-700">
                    Keyword
                  </label>
                  <input
                    name="search"
                    value={filters.search}
                    onChange={updateFilter}
                    placeholder="Job title or keyword"
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-blue-500"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-gray-700">
                    Location
                  </label>
                  <input
                    name="location"
                    value={filters.location}
                    onChange={updateFilter}
                    placeholder="City or location"
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-blue-500"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-gray-700">
                    Job Type
                  </label>
                  <select
                    name="job_type"
                    value={filters.job_type}
                    onChange={updateFilter}
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
                  >
                    <option value="">All job types</option>
                    <option value="full_time">Full Time</option>
                    <option value="part_time">Part Time</option>
                    <option value="contract">Contract</option>
                    <option value="internship">Internship</option>
                    <option value="remote">Remote</option>
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-gray-700">
                    Experience Level
                  </label>
                  <select
                    name="experience_level"
                    value={filters.experience_level}
                    onChange={updateFilter}
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
                  >
                    <option value="">All experience levels</option>
                    <option value="fresher">Fresher</option>
                    <option value="entry_level">Entry Level</option>
                    <option value="mid_level">Mid Level</option>
                    <option value="senior_level">Senior Level</option>
                    <option value="executive">Executive</option>
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-gray-700">
                    Minimum Salary (₹ / year)
                  </label>
                  <input
                    type="number"
                    min="0"
                    name="salary_min"
                    value={filters.salary_min}
                    onChange={updateFilter}
                    placeholder="e.g. 300000"
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-gray-700">
                    Maximum Salary (₹ / year)
                  </label>
                  <input
                    type="number"
                    min="0"
                    name="salary_max"
                    value={filters.salary_max}
                    onChange={updateFilter}
                    placeholder="e.g. 800000"
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium text-gray-700">
                    Sort By
                  </label>
                  <select
                    name="sort_by"
                    value={filters.sort_by}
                    onChange={updateFilter}
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
                  >
                    <option value="newest">Newest First</option>
                    <option value="oldest">Oldest First</option>
                    <option value="salary_high">Highest Salary</option>
                    <option value="salary_low">Lowest Salary</option>
                  </select>
                </div>
              </div>

              <button
                type="submit"
                className="mt-7 flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white hover:bg-blue-700"
              >
                <Search size={17} />
                Apply Filters
              </button>

              <button
                type="button"
                onClick={clearFilters}
                className="mt-3 flex w-full items-center justify-center gap-2 rounded-lg border border-gray-300 px-4 py-3 text-sm font-semibold text-gray-700 hover:bg-gray-50"
              >
                <RefreshCcw size={15} />
                Clear Filters
              </button>
            </form>
          </aside>

          <div>
            <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-xl font-bold text-gray-900">
                  Available Jobs
                </h2>

                <p className="mt-1 text-sm text-gray-500">
                  {pagination.total} job(s) found
                </p>
              </div>
            </div>

            {loading && (
              <div className="rounded-xl bg-white py-16 text-center text-gray-500">
                Loading jobs...
              </div>
            )}

            {!loading && error && (
              <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-center text-red-600">
                {error}
              </div>
            )}

            {!loading && !error && jobs.length === 0 && (
              <div className="rounded-xl border border-gray-200 bg-white p-12 text-center">
                <h3 className="text-lg font-semibold text-gray-900">
                  No matching jobs found
                </h3>
                <p className="mt-2 text-sm text-gray-500">
                  Try changing your search terms or clearing some filters.
                </p>
                <button
                  onClick={clearFilters}
                  className="mt-5 font-semibold text-blue-600 hover:underline"
                >
                  Clear all filters
                </button>
              </div>
            )}

            {!loading && !error && jobs.length > 0 && (
              <>
                <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
                  {jobs.map((job) => (
                    <JobCard key={job.id} job={job} />
                  ))}
                </div>

                <div className="mt-10 flex flex-wrap items-center justify-center gap-2">
                  <button
                    disabled={pagination.page <= 1}
                    onClick={() => changePage(pagination.page - 1)}
                    className="rounded-lg border px-4 py-2 text-sm disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    Previous
                  </button>

                  <span className="px-4 text-sm text-gray-600">
                    Page {pagination.page} of {pagination.total_pages}
                  </span>

                  <button
                    disabled={pagination.page >= pagination.total_pages}
                    onClick={() => changePage(pagination.page + 1)}
                    className="rounded-lg border px-4 py-2 text-sm disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    Next
                  </button>
                </div>
              </>
            )}
          </div>
        </section>
      </main>

      <Footer />
    </>
  );
}

export default Jobs;
