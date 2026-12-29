
import { Link } from "react-router-dom";
import {
  MapPin,
  BriefcaseBusiness,
  ArrowUpRight,
} from "lucide-react";

export function formatSalary(min, max) {
  const format = (amount) => `₹${(amount / 100000).toFixed(1)} LPA`;

  if (min == null && max == null) return "Salary not disclosed";
  if (min != null && max != null) return `${format(min)} - ${format(max)}`;
  if (min != null) return `From ${format(min)}`;

  return `Up to ${format(max)}`;
}

function JobCard({ job }) {
  return (
    <article className="rounded-2xl border border-gray-200 bg-white p-6 transition hover:-translate-y-1 hover:shadow-lg">
      <div className="flex items-start justify-between">
        <div className="rounded-xl bg-blue-50 p-3 text-blue-600">
          <BriefcaseBusiness size={25} />
        </div>

        <span className="rounded-full bg-green-50 px-3 py-1 text-xs font-medium capitalize text-green-700">
          {job.job_type?.replaceAll("_", " ")}
        </span>
      </div>

      <h3 className="mt-5 text-lg font-bold text-gray-900">
        {job.title}
      </h3>

      <p className="mt-2 text-sm capitalize text-gray-500">
        {job.experience_level?.replaceAll("_", " ") || "Experience not specified"}
      </p>

      <div className="mt-5 space-y-3 text-sm text-gray-500">
        <p className="flex items-center gap-2">
          <MapPin size={16} />
          {job.location || "Location not specified"}
        </p>

        <p className="font-semibold text-gray-900">
          {formatSalary(job.salary_min, job.salary_max)}
        </p>
      </div>

      <Link
        to={`/jobs/${job.id}`}
        className="mt-6 flex w-full items-center justify-center gap-2 rounded-xl border border-blue-600 px-4 py-3 text-sm font-semibold text-blue-600 transition hover:bg-blue-600 hover:text-white"
      >
        View Details
        <ArrowUpRight size={16} />
      </Link>
    </article>
  );
}

export default JobCard;
