import React from 'react';
import {
  HelpCircle, Play, Activity, Network, Layers, AlertTriangle,
  Crosshair, BarChart3, FileText, Settings, User, GraduationCap, ArrowRight
} from 'lucide-react';
import { METRIC_GLOSSARY } from '../components/common/InfoTooltip';

const PAGE_GUIDES = [
  { id: 'dashboard', icon: Activity, color: '#2563eb', title: 'Dashboard', desc: 'Central security overview showing KPI metrics, bounded Network Health Score (0–100%), live simulation traffic controls (Pause/Resume/Step), Latest AI Anomaly Detection card, Open Threats triage, and safe security event injection buttons.' },
  { id: 'devices', icon: Network, color: '#059669', title: 'Network Inventory & Map', desc: 'Displays all enrolled and observed network devices with search, role/status filters, Risk & Trust scores, an interactive zoomable Network Map, live flow telemetry, and a slide-out Device Inspector Drawer.' },
  { id: 'digital-twin', icon: Layers, color: '#7c3aed', title: 'Digital Twin', desc: 'Displays the living in-memory NetworkX graph synchronized with the relational database, visually distinguishing structural infrastructure links from observed traffic edges and flagging high-risk/isolated nodes.' },
  { id: 'threats', icon: AlertTriangle, color: '#dc2626', title: 'Threats & Security Alerts', desc: 'Tracks de-duplicated rule-based alerts, AI anomaly detections, confidence scores, lifecycle workflows (New, Investigating, Contained, Resolved, False Positive), and audit trails.' },
  { id: 'what-if', icon: Crosshair, color: '#0f766e', title: 'What-If Simulation Engine', desc: 'Safely evaluates hypothetical attacker lateral movement from any chosen host across structural hops toward crown-jewel servers/databases, plus non-destructive Simulated Isolation.' },
  { id: 'analytics', icon: BarChart3, color: '#2563eb', title: 'Analytics & Telemetry', desc: 'Server-side SQL aggregations rendering 7 accessible light-themed charts with 15m/1h/All time windows, SIMULATED vs OBSERVED filtering, and tabular accessibility toggles.' },
  { id: 'reports', icon: FileText, color: '#334155', title: 'Security Reports', desc: 'Generates the 11-section executive NetGuardian Security Report including health breakdown, attack paths (labeled HYPOTHETICAL), limitations disclaimer, print view, and multi-page PDF export.' },
  { id: 'settings', icon: Settings, color: '#475569', title: 'Settings & System Status', desc: 'Live subsystem health probes (Backend, SQLite, AI Engine, Digital Twin, Collector), configurable rule thresholds (Admin only; Analyst read-only), and authorized Live Mode controls.' },
  { id: 'profile', icon: User, color: '#2563eb', title: 'User Profile & Security', desc: 'Displays authenticated role permissions, allows PBKDF2-backed password rotation enforcing complexity rules, and lets you replay the onboarding tour or sign out.' },
];

export default function HelpPage({ onNavigate, onOpenDemo, onOpenOnboarding }) {
  return (
    <div style={{ padding: '24px 0', maxWidth: 1120, margin: '0 auto' }}>
      {/* Header + Prominent Start Demo */}
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16, marginBottom: 24 }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 38, height: 38, borderRadius: 10, background: '#eff6ff', border: '1px solid #bfdbfe', color: '#2563eb', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <HelpCircle size={20} />
            </div>
            <div>
              <h1 style={{ fontSize: '1.5rem', fontWeight: 800, color: '#0f172a', margin: 0 }}>
                Help Center & Platform Guide
              </h1>
              <p style={{ fontSize: '0.8125rem', color: '#64748b', marginTop: 2 }}>
                Documentation for NetGuardian pages, scoring metrics, and the 12-step interactive demonstration.
              </p>
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <button onClick={onOpenDemo} className="btn btn-warning" style={{ fontWeight: 800, padding: '10px 18px' }}>
            <Play size={15} fill="#d97706" />
            Start Demo
          </button>
          <button onClick={onOpenOnboarding} className="btn btn-secondary">
            <GraduationCap size={15} />
            Replay Quick Tour
          </button>
        </div>
      </div>

      {/* Guided Demo Walkthrough Overview */}
      <div className="ng-card" style={{ marginBottom: 24, background: 'linear-gradient(135deg, #fffbeb 0%, #ffffff 100%)', borderColor: '#fde68a' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 12, marginBottom: 12 }}>
          <div>
            <span style={{ fontSize: '0.7rem', fontWeight: 800, color: '#b45309', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
              Interactive Walkthrough · 12 Steps
            </span>
            <h2 style={{ fontSize: '1.125rem', fontWeight: 800, color: '#0f172a', marginTop: 2 }}>
              How the Guided Security Demo Works
            </h2>
          </div>
          <button onClick={onOpenDemo} className="btn btn-warning btn-sm" style={{ fontWeight: 700 }}>
            <Play size={13} fill="#d97706" /> Launch 12-Step Demo
          </button>
        </div>
        <p style={{ fontSize: '0.85rem', color: '#334155', lineHeight: 1.7, marginBottom: 12 }}>
          Imagine a small campus network operating smoothly at <strong>100% health</strong>. Clicking <strong>Start Demo</strong> steps through baseline creation, normal traffic flows, an unregistered device (<code>Rogue-Laptop-99</code>) joining the switch, port-scan reconnaissance, deterministic Rule + Isolation Forest AI detection, Dashboard triage, Digital Twin highlighting, What-If lateral attack-path calculation toward the Database, and non-destructive Simulated Isolation reducing reachable targets to <strong>0</strong>.
        </p>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', fontSize: '0.75rem', color: '#78350f', fontWeight: 600 }}>
          <span>Steps 1–2: Normal Baseline</span>
          <span>·</span>
          <span>Steps 3–6: Rogue Join + Detection</span>
          <span>·</span>
          <span>Steps 7–8: Dashboard & Twin Highlight</span>
          <span>·</span>
          <span>Steps 9–12: What-If & Simulated Isolation</span>
        </div>
      </div>

      {/* "What does this mean?" Glossary */}
      <div style={{ marginBottom: 24 }}>
        <h2 style={{ fontSize: '1.0625rem', fontWeight: 800, color: '#0f172a', marginBottom: 12 }}>
          Key Concepts — &ldquo;What does this mean?&rdquo;
        </h2>
        <div className="help-grid">
          {Object.entries(METRIC_GLOSSARY).map(([key, item]) => (
            <div key={key} className="ng-card-sm" style={{ background: '#ffffff' }}>
              <div style={{ fontWeight: 700, fontSize: '0.875rem', color: '#1d4ed8', marginBottom: 4 }}>
                {item.title}
              </div>
              <p style={{ fontSize: '0.8125rem', color: '#334155', lineHeight: 1.6, margin: 0 }}>
                {item.body}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Page-by-Page Reference */}
      <div>
        <h2 style={{ fontSize: '1.0625rem', fontWeight: 800, color: '#0f172a', marginBottom: 12 }}>
          Console Pages Reference
        </h2>
        <div className="help-grid">
          {PAGE_GUIDES.map((g) => {
            const Icon = g.icon;
            return (
              <div key={g.id} className="ng-card" style={{ padding: 16, display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: 12 }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
                    <span style={{ width: 28, height: 28, borderRadius: 8, background: '#f8fafc', border: '1px solid #e2e8f0', display: 'flex', alignItems: 'center', justifyContent: 'center', color: g.color }}>
                      <Icon size={15} />
                    </span>
                    <span style={{ fontWeight: 800, fontSize: '0.9375rem', color: '#0f172a' }}>{g.title}</span>
                  </div>
                  <p style={{ fontSize: '0.8125rem', color: '#475569', lineHeight: 1.6, margin: 0 }}>
                    {g.desc}
                  </p>
                </div>
                <button
                  onClick={() => onNavigate(g.id)}
                  className="btn btn-ghost btn-sm"
                  style={{ alignSelf: 'flex-start', color: '#2563eb', fontWeight: 700, paddingLeft: 0 }}
                >
                  Open {g.title} <ArrowRight size={13} />
                </button>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
