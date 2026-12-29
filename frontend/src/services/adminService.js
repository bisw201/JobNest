
import api from "./api";

// User management
export const getAllUsers = async () => {
  const response = await api.get("/admin/users");
  return response.data;
};

export const getUserById = async (userId) => {
  const response = await api.get(`/admin/users/${userId}`);
  return response.data;
};

export const activateUser = async (userId) => {
  const response = await api.patch(
    `/admin/users/${userId}/activate`
  );
  return response.data;
};

export const deactivateUser = async (userId) => {
  const response = await api.patch(
    `/admin/users/${userId}/deactivate`
  );
  return response.data;
};

// Job management
export const getAllAdminJobs = async () => {
  const response = await api.get("/admin/jobs");
  return response.data;
};

export const moderateJob = async (jobId, newStatus) => {
  const response = await api.patch(
    `/admin/jobs/${jobId}/status`,
    { status: newStatus }
  );
  return response.data;
};

export const deleteAdminJob = async (jobId) => {
  const response = await api.delete(`/admin/jobs/${jobId}`);
  return response.data;
};
