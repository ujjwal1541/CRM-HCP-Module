import React, { useEffect, useRef, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { pushUser, sendMessage } from "../store/chatSlice";

export default function ChatPanel() {
  const dispatch = useDispatch();
  const { messages, status } = useSelector((s) => s.chat);
  const [input, setInput] = useState("");
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const submit = (e) => {
    e.preventDefault();
    const text = input.trim();
    if (!text || status === "loading") return;
    dispatch(pushUser(text));
    dispatch(sendMessage(text));
    setInput("");
  };

  return (
    <section className="panel chat">
      <div className="panel-header">
        <h2>AI Assistant</h2>
        <p>Powered by LangGraph + Groq · gemma2-9b-it</p>
      </div>

      <div className="messages" ref={scrollRef}>
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <div>
              <div className="bubble">{m.content}</div>
              {m.tools && m.tools.length > 0 && (
                <div className="tools">
                  {m.tools.map((t, j) => (
                    <span key={j} className="tool-chip">{t}</span>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {status === "loading" && (
          <div className="msg assistant"><div className="bubble">Thinking…</div></div>
        )}
      </div>

      <div className="hint">
        Try: "Met Dr. Chen today, shared brochure, positive tone" · "Change sentiment to Neutral" · "Suggest a follow-up" · "Save it"
      </div>

      <form className="composer" onSubmit={submit}>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Describe the interaction or ask me to edit a field…"
        />
        <button type="submit" disabled={status === "loading"}>Send</button>
      </form>
    </section>
  );
}
