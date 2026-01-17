import { fetchEventSource } from '@microsoft/fetch-event-source';

const API_BASE_URL = "http://localhost:8000";

export const sendMessage = async (text, imageFile, onChunk) => {
  const formData = new FormData();
  formData.append("message", text);
  if (imageFile) {
    formData.append("file", imageFile);
  }

  try {
    await fetchEventSource(`${API_BASE_URL}/chat`, {
      method: "POST",
      body: formData,
      onmessage(msg) {
        if (msg.data === '[DONE]') {
          return;
        }
        if (!msg.data) {
          return;
        }
        try {
          const data = JSON.parse(msg.data);
          onChunk(data);
        } catch (e) {
          console.error("Parse error", e, "Data:", msg.data);
        }
      },
      onerror(err) {
        console.error("EventSource Error", err);
        throw err; // rethrow to stop retrying by default if wanted, or handle retry
      },
      openWhenHidden: true
    });
  } catch (err) {
    console.error("Fetch failed", err);
    throw err;
  }
};
