
import { useEffect, useState } from "react";
import {
  Link,
  useLocation,
  useNavigate,
  useParams,
} from "react-router-dom";

import {
  ArrowLeft,
  MapPin,
  BriefcaseBusiness,
  Bookmark,
  Send,
} from "lucide-react";

import Navbar from "../components/layout/Navbar";
import Footer from "../components/layout/Footer";

import { getJobById } from "../services/jobService";
import { formatSalary } from "../components/jobs/JobCard";

import { useAuth } from "../context/AuthContext";

import {
  applyForJob,
  getMyApplications,
} from "../services/applicationService";

import {
  getSavedJobs,
  saveJob,
  removeSavedJob,
} from "../services/savedJobService";

function JobDetails() {
  const { jobId } = useParams();

  const { user, isAuthenticated } = useAuth();

  const navigate = useNavigate();
  const location = useLocation();

  const [job, setJob] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [saved, setSaved] = useState(false);
  const [applied, setApplied] = useState(false);

  const [checkingActions, setCheckingActions] = useState(false);
  const [savingJob, setSavingJob] = useState(false);

  const [showApplicationForm, setShowApplicationForm] = useState(false);
  const [submittingApplication, setSubmittingApplication] = useState(false);

  const [coverLetter, setCoverLetter] = useState("");
  const [resumeUrl, setResumeUrl] = useState("");

  const [actionError, setActionError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  const isCandidate = user?.role === "candidate";

  // Fetch job details.
  useEffect(() => {
    const fetchJob = async () => {
      try {
        setLoading(true);
        setError("");

        const data = await getJobById(jobId);
        setJob(data);
      } catch (err) {
        console.error("Failed to fetch job details:", err);

        setError(
          err.response?.data?.detail || "Unable to load this job."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchJob();
  }, [jobId]);

  // Check whether the candidate already saved or applied.
  useEffect(() => {
    if (!isAuthenticated || !isCandidate) {
      setSaved(false);
      setApplied(false);
      return;
    }

    let active = true;

    const checkCandidateActions = async () => {
      setCheckingActions(true);

      try {
        const [savedJobs, applications] = await Promise.all([
          getSavedJobs(),
          getMyApplications(),
        ]);

        if (!active) return;

        setSaved(
          savedJobs.some(
            (item) => item.job_id === Number(jobId)
          )
        );

        setApplied(
          applications.some(
            (item) => item.job_id === Number(jobId)
          )
        );
      } catch (err) {
        console.error("Failed to check candidate actions:", err);

        if (active) {
          setActionError(
            "Unable to check your saved jobs or applications. Please refresh the page."
          );
        }
      } finally {
        if (active) {
          setCheckingActions(false);
        }
      }
    };

    checkCandidateActions();

    return () => {
      active = false;
    };
  }, [jobId, isAuthenticated, isCandidate]);

  // Save or remove a saved job.
  const handleSaveJob = async () => {
    if (!isAuthenticated) {
      navigate("/login", {
        state: { from: location },
      });
      return;
    }

    if (!isCandidate) return;

    setSavingJob(true);
    setActionError("");
    setSuccessMessage("");

    try {
      if (saved) {
        await removeSavedJob(Number(jobId));
        setSaved(false);
        setSuccessMessage("Job removed from your saved jobs.");
      } else {
        await saveJob(Number(jobId));
        setSaved(true);
        setSuccessMessage("Job saved successfully.");
      }
    } catch (err) {
      setActionError(
        err.response?.data?.detail || "Unable to update saved job."
      );
    } finally {
      setSavingJob(false);
    }
  };

  // Submit job application.
  const handleApply = async (event) => {
    event.preventDefault();

    if (!isAuthenticated) {
      navigate("/login", {
        state: { from: location },
      });
      return;
    }

    if (!isCandidate) return;

    setSubmittingApplication(true);
    setActionError("");
    setSuccessMessage("");

    const applicationData = {
      cover_letter: coverLetter.trim() || null,
      resume_url: resumeUrl.trim() || null,
    };

    try {
      await applyForJob(Number(jobId), applicationData);

      setApplied(true);
      setShowApplicationForm(false);
      setCoverLetter("");
      setResumeUrl("");

      setSuccessMessage(
        "Your application has been submitted successfully!"
      );
    } catch (err) {
      const message = err.response?.data?.detail;

      setActionError(
        message || "Unable to submit your application."
      );

      if (err.response?.status === 409) {
        setApplied(true);
      }
    } finally {
      setSubmittingApplication(false);
    }
  };

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-gray-50 px-6 py-12">
        <div className="mx-auto max-w-4xl">

          <Link
            to="/jobs"
            className="mb-8 inline-flex items-center gap-2 text-sm font-medium text-blue-600 hover:underline"
          >
            <ArrowLeft size={17} />
            Back to jobs
          </Link>

          {loading && (
            <p className="py-16 text-center text-gray-500">
              Loading job details...
            </p>
          )}

          {!loading && error && (
            <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-center text-red-600">
              {error}
            </div>
          )}

          {!loading && !error && job && (
            <article className="rounded-2xl border border-gray-200 bg-white p-8 shadow-sm">

              {/* Job Header */}
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <div className="mb-4 inline-flex rounded-xl bg-blue-50 p-3 text-blue-600">
                    <BriefcaseBusiness size={28} />
                  </div>

                  <h1 className="text-3xl font-bold text-gray-900">
                    {job.title}
                  </h1>

                  <p className="mt-3 flex items-center gap-2 text-gray-500">
                    <MapPin size={17} />
                    {job.location || "Location not specified"}
                  </p>
                </div>

                <span className="rounded-full bg-green-50 px-4 py-2 text-sm font-semibold capitalize text-green-700">
                  {job.job_type?.replaceAll("_", " ")}
                </span>
              </div>

              {/* Job Information */}
              <div className="my-8 grid gap-4 border-y border-gray-100 py-6 sm:grid-cols-3">
                <div>
                  <p className="text-sm text-gray-500">Salary</p>
                  <p className="mt-1 font-semibold text-gray-900">
                    {formatSalary(job.salary_min, job.salary_max)}
                  </p>
                </div>

                <div>
                  <p className="text-sm text-gray-500">Experience</p>
                  <p className="mt-1 font-semibold capitalize text-gray-900">
                    {job.experience_level?.replaceAll("_", " ") || "Not specified"}
                  </p>
                </div>

                <div>
                  <p className="text-sm text-gray-500">Job ID</p>
                  <p className="mt-1 font-semibold text-gray-900">
                    #{job.id}
                  </p>
                </div>
              </div>

              {/* Job Description */}
              <section>
                <h2 className="text-xl font-bold text-gray-900">
                  Job Description
                </h2>

                <p className="mt-4 whitespace-pre-line leading-7 text-gray-600">
                  {job.description}
                </p>
              </section>

              {/* Requirements */}
              {job.requirements && (
                <section className="mt-8">
                  <h2 className="text-xl font-bold text-gray-900">
                    Requirements
                  </h2>

                  <p className="mt-4 whitespace-pre-line leading-7 text-gray-600">
                    {job.requirements}
                  </p>
                </section>
              )}

              {/* Application Deadline */}
              {job.application_deadline && (
                <section className="mt-8">
                  <h2 className="text-sm font-semibold text-gray-900">
                    Application Deadline
                  </h2>

                  <p className="mt-2 text-gray-600">
                    {new Date(job.application_deadline).toLocaleDateString()}
                  </p>
                </section>
              )}

              {/* Candidate Actions */}
              <section className="mt-10 border-t border-gray-100 pt-8">

                {successMessage && (
                  <div className="mb-5 rounded-lg bg-green-50 p-4 text-sm text-green-700">
                    {successMessage}
                  </div>
                )}

                {actionError && (
                  <div className="mb-5 rounded-lg bg-red-50 p-4 text-sm text-red-700">
                    {actionError}
                  </div>
                )}

                {!isAuthenticated && (
                  <p className="mb-5 text-sm text-gray-600">
                    Sign in as a candidate to apply for this job or save it.
                  </p>
                )}

                {isAuthenticated && !isCandidate && (
                  <p className="mb-5 text-sm text-gray-600">
                    Job applications and saved jobs are available to candidate accounts.
                  </p>
                )}

                <div className="flex flex-wrap gap-3">

                  {/* Apply Button */}
                  {isCandidate && (
                    <button
                      type="button"
                      disabled={applied || checkingActions}
                      onClick={() => {
                        setActionError("");
                        setSuccessMessage("");
                        setShowApplicationForm(!showApplicationForm);
                      }}
                      className="flex items-center gap-2 rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-gray-400"
                    >
                      <Send size={18} />

                      {checkingActions
                        ? "Checking..."
                        : applied
                          ? "Already Applied"
                          : showApplicationForm
                            ? "Close Application"
                            : "Apply Now"}
                    </button>
                  )}

                  {/* Save Job Button */}
                  <button
                    type="button"
                    disabled={
                      savingJob ||
                      checkingActions ||
                      (isAuthenticated && !isCandidate)
                    }
                    onClick={handleSaveJob}
                    className="flex items-center gap-2 rounded-lg border border-gray-300 px-6 py-3 font-semibold text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    <Bookmark
                      size={18}
                      fill={saved ? "currentColor" : "none"}
                    />

                    {savingJob
                      ? "Please wait..."
                      : saved
                        ? "Saved"
                        : "Save Job"}
                  </button>

                  {!isAuthenticated && (
                    <Link
                      to="/login"
                      state={{ from: location }}
                      className="rounded-lg border border-blue-200 px-6 py-3 font-semibold text-blue-600 hover:bg-blue-50"
                    >
                      Login to Continue
                    </Link>
                  )}
                </div>

                {/* Application Form */}
                {showApplicationForm && isCandidate && !applied && (
                  <form
                    onSubmit={handleApply}
                    className="mt-8 rounded-xl border border-gray-200 bg-gray-50 p-6"
                  >
                    <h2 className="text-xl font-bold text-gray-900">
                      Apply for {job.title}
                    </h2>

                    <p className="mt-2 text-sm text-gray-500">
                      Submit your application to the employer.
                    </p>

                    <div className="mt-6">
                      <label className="mb-2 block text-sm font-medium text-gray-700">
                        Cover Letter
                      </label>

                      <textarea
                        value={coverLetter}
                        onChange={(event) =>
                          setCoverLetter(event.target.value)
                        }
                        maxLength={5000}
                        rows={6}
                        placeholder="Introduce yourself and explain why you are suitable for this position..."
                        className="w-full rounded-lg border border-gray-300 bg-white px-4 py-3 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />

                      <p className="mt-1 text-right text-xs text-gray-400">
                        {coverLetter.length}/5000 characters
                      </p>
                    </div>

                    <div className="mt-5">
                      <label className="mb-2 block text-sm font-medium text-gray-700">
                        Resume URL
                      </label>

                      <input
                        type="url"
                        value={resumeUrl}
                        onChange={(event) =>
                          setResumeUrl(event.target.value)
                        }
                        maxLength={500}
                        placeholder="https://example.com/my-resume.pdf"
                        className="w-full rounded-lg border border-gray-300 bg-white px-4 py-3 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                      />

                      <p className="mt-1 text-xs text-gray-500">
                        Optional. Provide a publicly accessible resume link.
                      </p>
                    </div>

                    <button
                      type="submit"
                      disabled={submittingApplication}
                      className="mt-6 rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
                    >
                      {submittingApplication
                        ? "Submitting..."
                        : "Submit Application"}
                    </button>
                  </form>
                )}

                {applied && (
                  <div className="mt-5 rounded-lg bg-green-50 p-4 text-sm text-green-700">
                    You have already applied for this position.

                    <Link
                      to="/candidate/applications"
                      className="ml-2 font-semibold underline"
                    >
                      View My Applications
                    </Link>
                  </div>
                )}

                {isCandidate && (
                  <p className="mt-5 text-sm text-gray-500">
                    Manage your applications and saved opportunities from your{" "}
                    <Link
                      to="/candidate/dashboard"
                      className="font-medium text-blue-600 hover:underline"
                    >
                      candidate dashboard
                    </Link>.
                  </p>
                )}
              </section>
            </article>
          )}
        </div>
      </main>

      <Footer />
    </>
  );
}

export default JobDetails;
