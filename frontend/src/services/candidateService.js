
import api from "./api";

export const getCandidateProfile = async (userId) => {
  const response = await api.get(`/candidate/${userId}`);
  return response.data;
};

export const createCandidateProfile = async (userId, profileData) => {
  const response = await api.post(
    `/candidate/profile?user_id=${userId}`,
    profileData
  );
  return response.data;
};

export const updateCandidateProfile = async (userId, profileData) => {
  const response = await api.patch(
    `/candidate/profile/${userId}`,
    profileData
  );
  return response.data;
};

export const deleteCandidateProfile = async (userId) => {
  const response = await api.delete(`/candidate/profile/${userId}`);
  return response.data;
};
