const BASE_URL = "";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(data?.detail || `Request failed (${res.status})`);
  }
  return data;
}

async function upload(path, formData, token) {
  const res = await fetch(`${BASE_URL}${path}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: formData,
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(data?.detail || `Request failed (${res.status})`);
  }
  return data;
}

export const api = {
  messageContacts: (token, signal) =>
    request("/messages", { signal, headers: { Authorization: `Bearer ${token}` } }),
  messageHistory: (id, token, signal) =>
    request(`/messages/${id}`, { signal, headers: { Authorization: `Bearer ${token}` } }),
  sendMessage: (id, text, token) =>
    request(`/messages/${id}`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify({ text }),
    }),
  adminUsers: (token) => request('/admin/users', {headers: {Authorization: `Bearer ${token}`}}),
  adminAction: (id, action, token) => request(`/admin/users/${encodeURIComponent(id)}/${action}`, {method: 'POST', headers: {Authorization: `Bearer ${token}`}}),
  register: (payload) =>
    request("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) =>
    request("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: (token) =>
    request("/users/me", { headers: { Authorization: `Bearer ${token}` } }),
  searchUsers: (query, token) =>
    request(`/users/search?q=${encodeURIComponent(query)}`, {
      headers: { Authorization: `Bearer ${token}` },
    }),
  myPapers: (token, signal) =>
    request("/papers", { signal, headers: { Authorization: `Bearer ${token}` } }),
  extractPaperTopics: (id, token) =>
    request(`/papers/${id}/extract-text`, {
      method: "POST",
      signal: AbortSignal.timeout(30_000),
      headers: { Authorization: `Bearer ${token}` },
    }),
  uploadPaper: ({ title, abstract, file, coAuthorIds }, token) => {
    const formData = new FormData();
    formData.append("title", title);
    formData.append("abstract", abstract);
    if (coAuthorIds?.length) formData.append("co_author_ids", coAuthorIds.join(","));
    formData.append("file", file);
    formData.append("generate_topics", "false");
    return upload("/papers", formData, token);
  },
};
