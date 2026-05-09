const API_URL = "http://localhost:8000/chat";

export async function sendMessage(payload) {
  const response = await fetch(API_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`Backend retornou status ${response.status}`);
  }

  return response.json();
}
