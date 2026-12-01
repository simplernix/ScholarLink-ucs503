import { useEffect, useState } from "react";
import { api } from "./api";
import "./Messages.css";

function usePolling(load, delay = 4000) {
  const [result, setResult] = useState({ load: null, data: [], error: "" });
  useEffect(() => {
    if (!load) return;
    const controller = new AbortController();
    let timer;
    async function refresh() {
      try {
        const data = await load(controller.signal);
        if (!controller.signal.aborted) setResult({ load, data, error: "" });
      } catch (error) {
        if (!controller.signal.aborted) {
          setResult((previous) => ({
            load,
            data: previous.load === load ? previous.data : [],
            error: error.message,
          }));
        }
      }
      if (!controller.signal.aborted) timer = setTimeout(refresh, delay);
    }
    refresh();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [load, delay]);
  return result.load === load ? result : { data: [], error: "", loading: !!load };
}

function Conversation({ contact, user, token }) {
  const [load] = useState(() => (signal) => api.messageHistory(contact.id, token, signal));
  const { data: history, error, loading } = usePolling(load);
  const [recent, setRecent] = useState([]);
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [sendError, setSendError] = useState("");
  const messages = history.concat(recent.filter((message) =>
    !history.some((saved) => saved.id === message.id)
  )).sort((a, b) => Date.parse(a.created_at) - Date.parse(b.created_at) || a.id.localeCompare(b.id));

  async function send(event) {
    event.preventDefault();
    if (sending || !draft.trim()) return;
    setSending(true);
    setSendError("");
    try {
      const message = await api.sendMessage(contact.id, draft.trim(), token);
      setRecent((previous) => [...previous, message]);
      setDraft("");
    } catch (error) {
      setSendError(error.message);
    } finally {
      setSending(false);
    }
  }

  return (
    <section className="sl-conversation" aria-label={`Conversation with ${contact.full_name}`}>
      <h2>{contact.full_name}</h2>
      {error && <p role="alert">{error}</p>}
      <ol className="sl-message-history" aria-label="Message history">
        {messages.map((message) => (
          <li key={message.id} className={message.sender_id === user.id ? "sent" : ""}>
            <p>{message.text}</p>
            <time dateTime={message.created_at}>
              {new Date(message.created_at).toLocaleString()}
            </time>
          </li>
        ))}
      </ol>
      {loading && <p role="status">Loading messages…</p>}
      {!loading && !error && !messages.length && <p>No messages yet.</p>}
      <form onSubmit={send}>
        <label htmlFor="message-text">Message</label>
        <textarea id="message-text" value={draft} maxLength={2000} disabled={sending}
          onChange={(event) => setDraft(event.target.value)} rows={3} required />
        {sendError && <p role="alert">{sendError}</p>}
        <button type="submit" disabled={sending || !draft.trim()}>
          {sending ? "Sending…" : "Send"}
        </button>
      </form>
    </section>
  );
}

export default function Messages({ user, token }) {
  const [load] = useState(() => (signal) => api.messageContacts(token, signal));
  const { data: contacts, error, loading } = usePolling(load);
  const [contact, setContact] = useState(null);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState(null);
  const [searching, setSearching] = useState(false);
  const [searchError, setSearchError] = useState("");

  async function search(event) {
    event.preventDefault();
    if (!query.trim() || searching) return;
    setSearching(true);
    setSearchError("");
    setResults(null);
    try {
      const users = await api.searchUsers(query.trim(), token);
      setResults(users.filter((result) => result.id !== user.id));
    } catch (error) {
      setSearchError(error.message);
    } finally {
      setSearching(false);
    }
  }

  function contactList(users) {
    return <ul>{users.map((person) => (
      <li key={person.id}>
        <button type="button" aria-pressed={contact?.id === person.id} onClick={() => setContact(person)}>
          {person.full_name}<small>{person.email}</small>
        </button>
      </li>
    ))}</ul>;
  }

  return (
    <div className="sl-messages">
      <section aria-label="Find people and conversations">
        <form onSubmit={search}>
          <label htmlFor="message-search">Find a user</label>
          <input id="message-search" placeholder="Name or email" value={query}
            onChange={(event) => setQuery(event.target.value)} />
          <button type="submit" disabled={!query.trim() || searching}>
            {searching ? "Searching…" : "Search"}
          </button>
        </form>
        {searchError && <p role="alert">{searchError}</p>}
        {results && (results.length ? contactList(results) : <p>No matching users.</p>)}
        <h2>Conversations</h2>
        {error && <p role="alert">{error}</p>}
        {loading && <p role="status">Loading conversations…</p>}
        {!loading && !error && !contacts.length && <p>No conversations yet.</p>}
        {contactList(contacts)}
      </section>
      {contact ? <Conversation key={contact.id} contact={contact} user={user} token={token} />
        : <section><p>Select a conversation or search for a user.</p></section>}
    </div>
  );
}
