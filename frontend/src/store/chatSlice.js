import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { applyPatch } from "./formSlice";

export const sendMessage = createAsyncThunk(
  "chat/send",
  async (message, { getState, dispatch }) => {
    const { form, chat } = getState();
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message,
        form: form.values,
        history: chat.messages.map(({ role, content }) => ({ role, content })),
      }),
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    if (data.form_patch && Object.keys(data.form_patch).length) {
      dispatch(applyPatch(data.form_patch));
    }
    return data;
  }
);

const slice = createSlice({
  name: "chat",
  initialState: {
    messages: [
      {
        role: "assistant",
        content:
          "Hi! I'm your AI assistant. Describe an HCP interaction in plain English and I'll fill the form. Try: \"Met Dr. Chen today, positive discussion on cardiology drug X, shared the clinical brochure.\"",
        tools: [],
      },
    ],
    status: "idle",
    error: null,
  },
  reducers: {
    pushUser: (state, { payload }) => {
      state.messages.push({ role: "user", content: payload });
    },
  },
  extraReducers: (b) => {
    b.addCase(sendMessage.pending, (s) => { s.status = "loading"; s.error = null; });
    b.addCase(sendMessage.fulfilled, (s, { payload }) => {
      s.status = "idle";
      s.messages.push({
        role: "assistant",
        content: payload.reply,
        tools: payload.tool_calls || [],
      });
    });
    b.addCase(sendMessage.rejected, (s, { error }) => {
      s.status = "idle";
      s.error = error.message;
      s.messages.push({
        role: "assistant",
        content: `Error: ${error.message}`,
        tools: [],
      });
    });
  },
});

export const { pushUser } = slice.actions;
export default slice.reducer;
