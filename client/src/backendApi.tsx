import axios from "axios";

const API_URL = "http://localhost:8000";

// Create Axios instance
const api = axios.create({
  baseURL: API_URL,
});

// Add JWT token automatically to headers if exists
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("jwt_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
