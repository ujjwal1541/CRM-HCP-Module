import React from "react";
import InteractionForm from "./components/InteractionForm";
import ChatPanel from "./components/ChatPanel";

export default function App() {
  return (
    <div className="app">
      <InteractionForm />
      <ChatPanel />
    </div>
  );
}
