import { createSlice } from "@reduxjs/toolkit";

const empty = {
  hcp_name: "",
  interaction_date: "",
  interaction_type: "",
  sentiment: "",
  materials_shared: "",
  discussion_topic: "",
  notes: "",
  followup_action: "",
  followup_date: "",
};

const slice = createSlice({
  name: "form",
  initialState: { values: empty, lastPatched: [] },
  reducers: {
    applyPatch: (state, { payload }) => {
      const keys = Object.keys(payload || {});
      keys.forEach((k) => {
        if (k in state.values) state.values[k] = payload[k];
      });
      state.lastPatched = keys;
    },
    resetForm: (state) => {
      state.values = empty;
      state.lastPatched = [];
    },
  },
});

export const { applyPatch, resetForm } = slice.actions;
export default slice.reducer;
