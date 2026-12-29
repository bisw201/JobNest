
import api from "./api";

// Company profile
export const createEmployerProfile = async (profileData) => {
  const response = await api.post("/employer/profile", profileData);
  return response.data;
};

export const getMyEmployerProfile = async () => {
  const response = await api.get("/employer/profile/me");
  return response.data;
};

export const updateEmployerProfile = async (profileData) => {
  const response = await api.patch(
    "/employer/profile/me",
    profileData
  );
  return response.data;
};

// Employer job postings
export const createJob = async (jobData) => {
  const response = await api.post("/jobs/", jobData);
  return response.data;
};

export const getMyJobs = async () => {
  const response = await api.get("/jobs/my-jobs");
  return response.data;
};

export const updateJob = async (jobId, jobData) => {
  const response = await api.patch(`/jobs/${jobId}`, jobData);
  return response.data;
};

export const deleteJob = async (jobId) => {
  const response = await api.delete(`/jobs/${jobId}`);
  return response.data;
};

// Employer applications
export const getReceivedApplications = async () => {
  const response = await api.get("/applications/received");
  return response.data;
};

export const updateApplicationStatus = async (
  applicationId,
  newStatus
) => {
  const response = await api.patch(
    `/applications/${applicationId}/status`,
    { status: newStatus }
  );

  return response.data;
};
