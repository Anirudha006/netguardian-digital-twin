import React, { useState, useRef, useEffect } from 'react';
import { HelpCircle } from 'lucide-react';

export const METRIC_GLOSSARY = {
  risk_score: {
    title: 'Risk Score (0–100)',
    body: 'Measures current exposure for a device based on active open alerts, suspicious traffic behavior, anomalous volume, and asset criticality. Baseline clean devices stay at 0; isolated hosts drop significantly when links are cut.'
  },
  trust_score: {
    title: 'Trust Score (0–100)',
    body: 'Represents identity & registration assurance (HIGH tier: 95, MEDIUM: 80, LOW: 50, UNTRUSTED/Unregistered: 20) reduced when malicious alerts occur on that host.'
  },
  anomaly_score: {
    title: 'AI Anomaly Score (0.0–1.0)',
    body: 'Produced by the Isolation Forest ensemble from 8 traffic features (bytes, packets, connections, unique ports/IPs, failure rate, traffic rate). Scores ≥ 0.58 indicate statistical deviation from baseline, not proof of an attack.'
  },
  digital_twin: {
    title: 'Digital Twin',
    body: 'An in-memory NetworkX structural graph mirror synchronized with the relational database. It maps routers, switches, endpoints, servers, and crown-jewel databases to reason about reachability without touching live hardware.'
  },
  what_if: {
    title: 'What-If Attack Simulation',
    body: 'A safe hypothetical graph traversal computing which critical assets an attacker could reach across structural hops if a selected host were compromised, scored using source risk, target criticality, hop depth, and trust.'
  }
};

export default function InfoTooltip({ term = 'risk_score', label = 'What does this mean?', compact = false }) {
  const [open, setOpen] = useState(false);
  const wrapRef = useRef(null);
  const entry = METRIC_GLOSSARY[term] || METRIC_GLOSSARY.risk_score;

  useEffect(() => {
    if (!open) return;
    const handleOutside = (e) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    const handleEsc = (e) => {
      if (e.key === 'Escape') setOpen(false);
    };
    document.addEventListener('mousedown', handleOutside);
    document.addEventListener('keydown', handleEsc);
    return () => {
      document.removeEventListener('mousedown', handleOutside);
      document.removeEventListener('keydown', handleEsc);
    };
  }, [open]);

  return (
    <span className="ng-tooltip-wrap" ref={wrapRef}>
      <button
        type="button"
        className="ng-tooltip-btn"
        onClick={(e) => { e.stopPropagation(); setOpen(o => !o); }}
        aria-expanded={open}
        aria-label={`What does ${entry.title} mean?`}
        title={entry.body}
      >
        <HelpCircle size={11} />
        {!compact && <span>{label}</span>}
      </button>
      {open && (
        <div role="tooltip" className="ng-tooltip-popover">
          <div style={{ fontWeight: 700, color: '#0f172a', marginBottom: 4 }}>{entry.title}</div>
          <div style={{ color: '#334155' }}>{entry.body}</div>
        </div>
      )}
    </span>
  );
}
