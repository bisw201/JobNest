
import { useEffect, useState } from "react";
import { useAuth } from "../../context/AuthContext";
import {
  getCandidateProfile,
  createCandidateProfile,
  updateCandidateProfile,
} from "../../services/candidateService";

const emptyForm = {
  phone: "",
  location: "",
  headline: "",
  bio: "",
  skills: "",
  experience_years: "",
  resume_url: "",
  linkedin_url: "",
  github_url: "",
  portfolio_url: "",
};

function CandidateDashboard() {
  const { user } = useAuth();

  const [formData, setFormData] = useState(emptyForm);
  const [profileExists, setProfileExists] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    const loadProfile = async () => {
      try {
        const profile = await getCandidateProfile(user.id);

        setProfileExists(true);
        setFormData({
          phone: profile.phone || "",
          location: profile.location || "",
          headline: profile.headline || "",
          bio: profile.bio || "",
          skills: profile.skills?.join(", ") || "",
          experience_years: profile.experience_years ?? "",
          resume_url: profile.resume_url || "",
          linkedin_url: profile.linkedin_url || "",
          github_url: profile.github_url || "",
          portfolio_url: profile.portfolio_url || "",
        });
      } catch (err) {
        if (err.response?.status === 404) {
          setProfileExists(false);
        } else {
          setError(
            err.response?.data?.detail ||
            "Unable to load your candidate profile."
          );
        }
      } finally {
        setLoading(false);
      }
    };

    if (user?.id) {
      loadProfile();
    }
  }, [user]);

  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setSaving(true);
    setError("");
    setSuccess("");

    const profileData = {
      phone: formData.phone.trim() || null,
      location: formData.location.trim() || null,
      headline: formData.headline.trim() || null,
      bio: formData.bio.trim() || null,
      skills: formData.skills
        .split(",")
        .map((skill) => skill.trim())
        .filter(Boolean),
      experience_years:
        formData.experience_years === ""
          ? null
          : Number(formData.experience_years),
      resume_url: formData.resume_url.trim() || null,
      linkedin_url: formData.linkedin_url.trim() || null,
      github_url: formData.github_url.trim() || null,
      portfolio_url: formData.portfolio_url.trim() || null,
    };

    try {
      if (profileExists) {
        await updateCandidateProfile(user.id, profileData);
        setSuccess("Your profile has been updated successfully.");
      } else {
        await createCandidateProfile(user.id, profileData);
        setProfileExists(true);
        setSuccess("Your candidate profile has been created successfully.");
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Something went wrong while saving your profile."
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-500">Loading your dashboard...</p>
      </div>
    );
  }

  const inputClass =
    "w-full rounded-lg border border-gray-300 px-4 py-3 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100";

  return (
    <main className="min-h-screen bg-gray-50 px-4 py-10">
      <div className="mx-auto max-w-4xl">
        <div className="mb-8">
          <p className="text-sm font-medium text-blue-600">
            Candidate Dashboard
          </p>

          <h1 className="mt-2 text-3xl font-bold text-gray-900">
            Welcome, {user.name}!
          </h1>

          <p className="mt-2 text-gray-600">
            Complete your profile to help employers understand your experience
            and skills.
          </p>
        </div>

        <section className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm sm:p-8">
          <div className="mb-6">
            <h2 className="text-xl font-semibold text-gray-900">
              {profileExists ? "Your Candidate Profile" : "Create Your Profile"}
            </h2>

            <p className="mt-1 text-sm text-gray-500">
              You can update these details whenever you need.
            </p>
          </div>

          {error && (
            <div className="mb-5 rounded-lg bg-red-50 p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          {success && (
            <div className="mb-5 rounded-lg bg-green-50 p-3 text-sm text-green-700">
              {success}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label className="mb-2 block text-sm font-medium">
                  Full Name
                </label>
                <input
                  value={user.name}
                  disabled
                  className={`${inputClass} bg-gray-100`}
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium">
                  Email
                </label>
                <input
                  value={user.email}
                  disabled
                  className={`${inputClass} bg-gray-100`}
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium">
                  Phone
                </label>
                <input
                  name="phone"
                  value={formData.phone}
                  onChange={handleChange}
                  maxLength={20}
                  className={inputClass}
                  placeholder="Your phone number"
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium">
                  Location
                </label>
                <input
                  name="location"
                  value={formData.location}
                  onChange={handleChange}
                  maxLength={150}
                  className={inputClass}
                  placeholder="City, State"
                />
              </div>
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium">
                Professional Headline
              </label>
              <input
                name="headline"
                value={formData.headline}
                onChange={handleChange}
                maxLength={200}
                className={inputClass}
                placeholder="Python Backend Developer | FastAPI | PostgreSQL"
              />
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium">
                About You
              </label>
              <textarea
                name="bio"
                value={formData.bio}
                onChange={handleChange}
                rows={4}
                className={inputClass}
                placeholder="Tell employers about yourself..."
              />
            </div>

            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label className="mb-2 block text-sm font-medium">
                  Skills
                </label>
                <input
                  name="skills"
                  value={formData.skills}
                  onChange={handleChange}
                  className={inputClass}
                  placeholder="Python, FastAPI, SQL, React"
                />
                <p className="mt-1 text-xs text-gray-500">
                  Separate skills with commas.
                </p>
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium">
                  Years of Experience
                </label>
                <input
                  type="number"
                  name="experience_years"
                  min="0"
                  value={formData.experience_years}
                  onChange={handleChange}
                  className={inputClass}
                  placeholder="0"
                />
              </div>
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium">
                Resume URL
              </label>
              <input
                type="url"
                name="resume_url"
                value={formData.resume_url}
                onChange={handleChange}
                maxLength={500}
                className={inputClass}
                placeholder="https://..."
              />
            </div>

            <div className="grid gap-5 sm:grid-cols-2">
              <div>
                <label className="mb-2 block text-sm font-medium">
                  LinkedIn URL
                </label>
                <input
                  type="url"
                  name="linkedin_url"
                  value={formData.linkedin_url}
                  onChange={handleChange}
                  maxLength={500}
                  className={inputClass}
                  placeholder="https://linkedin.com/in/..."
                />
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium">
                  GitHub URL
                </label>
                <input
                  type="url"
                  name="github_url"
                  value={formData.github_url}
                  onChange={handleChange}
                  maxLength={500}
                  className={inputClass}
                  placeholder="https://github.com/..."
                />
              </div>
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium">
                Portfolio URL
              </label>
              <input
                type="url"
                name="portfolio_url"
                value={formData.portfolio_url}
                onChange={handleChange}
                maxLength={500}
                className={inputClass}
                placeholder="https://yourportfolio.com"
              />
            </div>

            <button
              type="submit"
              disabled={saving}
              className="w-full rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60 sm:w-auto"
            >
              {saving
                ? "Saving..."
                : profileExists
                  ? "Update Profile"
                  : "Create Profile"}
            </button>
          </form>
        </section>
      </div>
    </main>
  );
}

export default CandidateDashboard;
