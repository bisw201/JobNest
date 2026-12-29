
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  BriefcaseBusiness,
  Save,
} from "lucide-react";

import Navbar from "../../components/layout/Navbar";
import Footer from "../../components/layout/Footer";
import { createJob } from "../../services/employerService";

const initialFormData = {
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

const getErrorMessage = (error) => {
  const detail = error.response?.data?.detail;

  if (typeof detail === "string") return detail;

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(", ");
  }

  return "Unable to create job posting. Please try again.";
};

function CreateJob() {
  const navigate = useNavigate();

  const [formData, setFormData] = useState(initialFormData);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");

    const salaryMin =
      formData.salary_min === ""
        ? null
        : Number(formData.salary_min);

    const salaryMax =
      formData.salary_max === ""
        ? null
        : Number(formData.salary_max);

    if (
      salaryMin !== null &&
      salaryMax !== null &&
      salaryMax < salaryMin
    ) {
      setError(
        "Maximum salary cannot be lower than minimum salary."
      );
      return;
    }

    const payload = {
      title: formData.title.trim(),
      description: formData.description.trim(),
      requirements: formData.requirements.trim() || null,
      location: formData.location.trim() || null,
      job_type: formData.job_type,
      experience_level: formData.experience_level || null,
      salary_min: salaryMin,
      salary_max: salaryMax,
      application_deadline:
        formData.application_deadline || null,
    };

    setSubmitting(true);

    try {
      await createJob(payload);

      navigate("/employer/jobs", {
        replace: true,
        state: {
          successMessage: "Job posting created successfully.",
        },
      });
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-gray-50 px-4 py-10 sm:px-6">
        <div className="mx-auto max-w-4xl">
          <Link
            to="/employer/jobs"
            className="mb-6 inline-flex items-center gap-2 text-sm font-medium text-gray-600 hover:text-blue-600"
          >
            <ArrowLeft size={17} />
            Back to job postings
          </Link>

          <div className="mb-8">
            <div className="mb-3 flex items-center gap-3">
              <div className="rounded-xl bg-blue-100 p-3 text-blue-600">
                <BriefcaseBusiness size={27} />
              </div>

              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  Create Job Posting
                </h1>
                <p className="mt-1 text-sm text-gray-500">
                  Enter the details of the opportunity you want to advertise.
                </p>
              </div>
            </div>
          </div>

          <form
            onSubmit={handleSubmit}
            className="space-y-7 rounded-2xl border border-gray-200 bg-white p-6 shadow-sm sm:p-8"
          >
            {error && (
              <div
                role="alert"
                className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700"
              >
                {error}
              </div>
            )}

            {/* Basic information */}
            <section>
              <h2 className="mb-5 text-lg font-semibold text-gray-900">
                Basic information
              </h2>

              <div className="space-y-5">
                <div>
                  <label
                    htmlFor="title"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Job title *
                  </label>

                  <input
                    id="title"
                    name="title"
                    type="text"
                    value={formData.title}
                    onChange={handleChange}
                    required
                    minLength={3}
                    maxLength={200}
                    placeholder="e.g. Python Backend Developer"
                    className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                </div>

                <div>
                  <label
                    htmlFor="description"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Job description *
                  </label>

                  <textarea
                    id="description"
                    name="description"
                    value={formData.description}
                    onChange={handleChange}
                    required
                    minLength={20}
                    rows={6}
                    placeholder="Describe the role, responsibilities and expectations..."
                    className="w-full resize-y rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />

                  <p className="mt-1 text-right text-xs text-gray-400">
                    {formData.description.length} characters
                  </p>
                </div>

                <div>
                  <label
                    htmlFor="requirements"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Requirements
                  </label>

                  <textarea
                    id="requirements"
                    name="requirements"
                    value={formData.requirements}
                    onChange={handleChange}
                    rows={5}
                    placeholder="List the skills, qualifications and experience required..."
                    className="w-full resize-y rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                </div>
              </div>
            </section>

            <div className="border-t border-gray-100" />

            {/* Job details */}
            <section>
              <h2 className="mb-5 text-lg font-semibold text-gray-900">
                Job details
              </h2>

              <div className="grid gap-5 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="job_type"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Job type *
                  </label>

                  <select
                    id="job_type"
                    name="job_type"
                    value={formData.job_type}
                    onChange={handleChange}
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
                  <label
                    htmlFor="experience_level"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Experience level
                  </label>

                  <select
                    id="experience_level"
                    name="experience_level"
                    value={formData.experience_level}
                    onChange={handleChange}
                    className="w-full rounded-lg border border-gray-300 bg-white px-4 py-3 outline-none focus:border-blue-500"
                  >
                    <option value="">Select experience level</option>
                    <option value="fresher">Fresher</option>
                    <option value="entry_level">Entry level</option>
                    <option value="mid_level">Mid level</option>
                    <option value="senior_level">Senior level</option>
                    <option value="executive">Executive</option>
                  </select>
                </div>

                <div>
                  <label
                    htmlFor="location"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Job location
                  </label>

                  <input
                    id="location"
                    name="location"
                    type="text"
                    value={formData.location}
                    onChange={handleChange}
                    maxLength={150}
                    placeholder="e.g. Kolkata, India or Remote"
                    className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                  />
                </div>

                <div>
                  <label
                    htmlFor="application_deadline"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Application deadline
                  </label>

                  <input
                    id="application_deadline"
                    name="application_deadline"
                    type="date"
                    value={formData.application_deadline}
                    onChange={handleChange}
                    min={new Date().toLocaleDateString("en-CA")}
                    className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                  />
                </div>
              </div>
            </section>

            <div className="border-t border-gray-100" />

            {/* Salary */}
            <section>
              <h2 className="mb-2 text-lg font-semibold text-gray-900">
                Salary information
              </h2>

              <p className="mb-5 text-sm text-gray-500">
                Salary is optional. Leave both fields empty if you don't want to disclose it.
              </p>

              <div className="grid gap-5 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="salary_min"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Minimum salary
                  </label>

                  <input
                    id="salary_min"
                    name="salary_min"
                    type="number"
                    min="0"
                    step="1"
                    value={formData.salary_min}
                    onChange={handleChange}
                    placeholder="e.g. 300000"
                    className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                  />
                </div>

                <div>
                  <label
                    htmlFor="salary_max"
                    className="mb-2 block text-sm font-medium text-gray-700"
                  >
                    Maximum salary
                  </label>

                  <input
                    id="salary_max"
                    name="salary_max"
                    type="number"
                    min="0"
                    step="1"
                    value={formData.salary_max}
                    onChange={handleChange}
                    placeholder="e.g. 600000"
                    className="w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500"
                  />
                </div>
              </div>

              <p className="mt-2 text-xs text-gray-400">
                Enter annual salary amounts in your preferred currency unit, consistently with your job listings.
              </p>
            </section>

            {/* Actions */}
            <div className="flex flex-col-reverse gap-3 border-t border-gray-100 pt-6 sm:flex-row sm:justify-end">
              <Link
                to="/employer/jobs"
                className="rounded-lg border border-gray-300 px-5 py-3 text-center text-sm font-semibold text-gray-700 hover:bg-gray-50"
              >
                Cancel
              </Link>

              <button
                type="submit"
                disabled={submitting}
                className="inline-flex items-center justify-center gap-2 rounded-lg bg-blue-600 px-6 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Save size={17} />
                {submitting ? "Creating job..." : "Create Job"}
              </button>
            </div>
          </form>
        </div>
      </main>

      <Footer />
    </>
  );
}

export default CreateJob;
