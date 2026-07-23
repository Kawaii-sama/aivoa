import React from "react";

const LABELS = {
  critical: "Critical",
  major: "Major",
  minor: "Minor",
  unclassified: "Unclassified",
};

export default function RiskBadge({ level }) {
  const key = level && LABELS[level] ? level : "unclassified";
  return <span className={`badge ${key}`}>{LABELS[key]}</span>;
}
