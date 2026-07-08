import React from "react";
import { useSelector } from "react-redux";

const Field = ({ label, name, value, patched, type = "text", as = "input", options }) => {
  const cls = patched.includes(name) ? "filled" : "";
  const props = {
    className: cls,
    value: value || "",
    disabled: true,
    readOnly: true,
    placeholder: "— filled by AI —",
  };
  return (
    <div className="field">
      <label>{label}</label>
      {as === "textarea" ? (
        <textarea rows={3} {...props} />
      ) : as === "select" ? (
        <select {...props}>
          <option value="">{value || "—"}</option>
          {(options || []).map((o) => (
            <option key={o}>{o}</option>
          ))}
        </select>
      ) : (
        <input type={type} {...props} />
      )}
    </div>
  );
};

export default function InteractionForm() {
  const { values, lastPatched } = useSelector((s) => s.form);
  return (
    <section className="panel">
      <div className="panel-header">
        <h2>Interaction Details</h2>
        <p>
          <span className="badge">AI-controlled</span> &nbsp; Fields are updated
          only through the assistant on the right.
        </p>
      </div>
      <div className="form">
        <Field label="HCP Name" name="hcp_name" value={values.hcp_name} patched={lastPatched} />
        <Field label="Interaction Date" name="interaction_date" value={values.interaction_date} patched={lastPatched} type="date" />
        <Field label="Interaction Type" name="interaction_type" value={values.interaction_type} patched={lastPatched} as="select"
               options={["In-person Visit", "Phone Call", "Video Call", "Email", "Conference"]} />
        <Field label="Sentiment" name="sentiment" value={values.sentiment} patched={lastPatched} as="select"
               options={["Positive", "Neutral", "Negative"]} />
        <Field label="Materials Shared" name="materials_shared" value={values.materials_shared} patched={lastPatched} />
        <Field label="Discussion Topic" name="discussion_topic" value={values.discussion_topic} patched={lastPatched} />
        <Field label="Notes" name="notes" value={values.notes} patched={lastPatched} as="textarea" />
        <Field label="Follow-up Action" name="followup_action" value={values.followup_action} patched={lastPatched} as="textarea" />
        <Field label="Follow-up Date" name="followup_date" value={values.followup_date} patched={lastPatched} type="date" />
      </div>
    </section>
  );
}
