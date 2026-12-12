import axios from "axios";

const API_BASE = process.env.REACT_APP_API_BASE || "http://localhost:8000";
const CLIENT_ID_KEY = "aerix_client_id";

function getClientId() {
  let id = localStorage.getItem(CLIENT_ID_KEY);
  if (!id) {
    id =
      typeof crypto !== "undefined" && crypto.randomUUID
        ? crypto.randomUUID()
        : `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`;
    localStorage.setItem(CLIENT_ID_KEY, id);
  }
  return id;
}

const api = axios.create({ baseURL: API_BASE });
api.interceptors.request.use((config) => {
  config.headers = config.headers || {};
  config.headers["X-Client-ID"] = getClientId();
  return config;
});

export const sendMessage = async (message, sessionId, language = null, voiceMode = false) => {
  const payload = {
    message,
    session_id: sessionId,
  };
  if (language) {
    payload.language = language;
  }
  if (voiceMode) {
    payload.voice_mode = true;
  }
  const res = await api.post("/chat", payload);
  return res.data;
};

export const getHistory = async (sessionId) => {
  const res = await api.get(`/history/${sessionId}`);
  return res.data;
};

export const resetHistory = async (sessionId) => {
  await api.delete(`/history/${sessionId}`);
};

export const getSessions = async () => {
  const res = await api.get("/sessions");
  return res.data;
};

export const getSpeechAudioUrl = (text, lang = "si", gender = "female", speed = "") => {
  let url = `${API_BASE}/voice/speak?text=${encodeURIComponent(text)}&lang=${lang}&gender=${gender}`;
  if (speed) {
    url += `&speed=${encodeURIComponent(speed)}`;
  }
  return url;
};
