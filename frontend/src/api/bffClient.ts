import axios from "axios";

// All API calls go to the BFF ONLY — never directly to :8000 or :8001
const bffClient = axios.create({
  baseURL: "http://localhost:8002",
  headers: { "Content-Type": "application/json" },
  timeout: 8000,
});

export default bffClient;
