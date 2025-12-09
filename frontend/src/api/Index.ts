import axios from "axios";

export const http = axios.create({
	baseURL: import.meta.env.VITE_API_URL,
	timeout: 8000,
	withCredentials: true,
	headers: {
		"Content-Type": "application/json",
	},
});

export const httpFormat = axios.create({
	baseURL: import.meta.env.VITE_API_URL,
	timeout: 8000,
	withCredentials: true,
	headers: { "Content-Type": "multipart/form-data" },
});
export default http;
