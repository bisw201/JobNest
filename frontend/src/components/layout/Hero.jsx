
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Search, MapPin, ArrowRight } from "lucide-react";

function Hero() {
  const navigate = useNavigate();

  const [search, setSearch] = useState("");
  const [location, setLocation] = useState("");

  const handleSearch = (event) => {
    event.preventDefault();

    const params = new URLSearchParams();

    if (search.trim()) params.set("search", search.trim());
    if (location.trim()) params.set("location", location.trim());

    navigate(`/jobs?${params.toString()}`);
  };

  return (
    <section className="bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      <div className="mx-auto max-w-7xl px-6 py-24 text-center">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-blue-100 bg-white px-4 py-2 text-sm font-medium text-blue-700 shadow-sm">
          <span className="h-2 w-2 rounded-full bg-green-500" />
          Find your next opportunity
        </div>

        <h1 className="mx-auto max-w-4xl text-4xl font-extrabold tracking-tight text-gray-900 sm:text-5xl lg:text-6xl">
          Find a job that
          <span className="text-blue-600">
            {" "}moves your career forward.
          </span>
        </h1>

        <p className="mx-auto mt-6 max-w-2xl text-lg leading-8 text-gray-600">
          Discover opportunities, connect with great companies, and take
          the next step in your professional journey with JobNest.
        </p>

        <form
          onSubmit={handleSearch}
          className="mx-auto mt-10 flex max-w-3xl flex-col gap-3 rounded-2xl border border-gray-200 bg-white p-3 shadow-lg sm:flex-row"
        >
          <div className="flex flex-1 items-center gap-3 px-3">
            <Search className="h-5 w-5 shrink-0 text-gray-400" />

            <input
              type="text"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Job title or keyword"
              className="w-full py-3 text-sm text-gray-800 outline-none placeholder:text-gray-400"
            />
          </div>

          <div className="hidden w-px bg-gray-200 sm:block" />

          <div className="flex flex-1 items-center gap-3 px-3">
            <MapPin className="h-5 w-5 shrink-0 text-gray-400" />

            <input
              type="text"
              value={location}
              onChange={(event) => setLocation(event.target.value)}
              placeholder="City or location"
              className="w-full py-3 text-sm text-gray-800 outline-none placeholder:text-gray-400"
            />
          </div>

          <button
            type="submit"
            className="flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-7 py-3 font-semibold text-white transition hover:bg-blue-700"
          >
            Search Jobs
            <ArrowRight className="h-4 w-4" />
          </button>
        </form>

        <p className="mt-6 text-sm text-gray-500">
          Popular searches:{" "}
          {["Python Developer", "React Developer", "Backend Engineer"].map(
            (term, index) => (
              <span key={term}>
                <button
                  type="button"
                  onClick={() => navigate(`/jobs?search=${encodeURIComponent(term)}`)}
                  className="font-medium text-blue-600 hover:underline"
                >
                  {term}
                </button>
                {index < 2 && " · "}
              </span>
            )
          )}
        </p>
      </div>
    </section>
  );
}

export default Hero;
