/**
 * NetGuardian Security Audio Alarm & Siren System
 * Utilizes the browser-native Web Audio API (Zero external assets/network dependencies).
 * Fully self-contained, low latency, and offline-ready.
 */

let audioCtx = null;

function getAudioContext() {
  if (typeof window === 'undefined') return null;
  const AudioContextClass = window.AudioContext || window.webkitAudioContext;
  if (!AudioContextClass) return null;
  if (!audioCtx) {
    audioCtx = new AudioContextClass();
  }
  if (audioCtx.state === 'suspended') {
    audioCtx.resume().catch(() => {});
  }
  return audioCtx;
}

// Global user gesture unlocker for modern browser autoplay policies
if (typeof window !== 'undefined') {
  const unlockAudio = () => {
    if (audioCtx && audioCtx.state === 'suspended') {
      audioCtx.resume().catch(() => {});
    }
  };
  window.addEventListener('click', unlockAudio, { passive: true });
  window.addEventListener('keydown', unlockAudio, { passive: true });
  window.addEventListener('touchstart', unlockAudio, { passive: true });
}

export function isSoundMuted() {
  if (typeof localStorage === 'undefined') return false;
  return localStorage.getItem('ng_sound_muted') === 'true';
}

export function setSoundMuted(muted) {
  if (typeof localStorage !== 'undefined') {
    localStorage.setItem('ng_sound_muted', muted ? 'true' : 'false');
    window.dispatchEvent(new CustomEvent('ng_sound_changed', { detail: { muted } }));
  }
}

export function toggleSoundMuted() {
  const next = !isSoundMuted();
  setSoundMuted(next);
  return next;
}

/**
 * Plays an emergency security breach siren tone (alternating two-tone pulsating sweep).
 */
export function playBreachAlarm() {
  if (isSoundMuted()) return;

  try {
    const ctx = getAudioContext();
    if (!ctx) return;

    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();

    osc.type = 'sawtooth';

    // Emergency siren pitch modulation (880Hz <-> 620Hz sweeps)
    osc.frequency.setValueAtTime(880, now);
    osc.frequency.exponentialRampToValueAtTime(620, now + 0.18);
    osc.frequency.exponentialRampToValueAtTime(880, now + 0.36);
    osc.frequency.exponentialRampToValueAtTime(620, now + 0.54);
    osc.frequency.exponentialRampToValueAtTime(880, now + 0.72);
    osc.frequency.exponentialRampToValueAtTime(620, now + 0.90);
    osc.frequency.exponentialRampToValueAtTime(880, now + 1.08);

    // Audio volume envelope (smooth ramp in, sustained pulse, clean ramp out)
    gain.gain.setValueAtTime(0.001, now);
    gain.gain.linearRampToValueAtTime(0.20, now + 0.05);
    gain.gain.setValueAtTime(0.20, now + 1.05);
    gain.gain.linearRampToValueAtTime(0.001, now + 1.25);

    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.start(now);
    osc.stop(now + 1.28);
  } catch (err) {
    console.warn("Failed to play breach alarm audio:", err);
  }
}

/**
 * Plays a quick test chime to verify the audio system is functional.
 */
export function playTestTone() {
  try {
    const ctx = getAudioContext();
    if (!ctx) return;

    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();

    osc.type = 'sine';
    osc.frequency.setValueAtTime(523.25, now); // C5
    osc.frequency.setValueAtTime(659.25, now + 0.12); // E5
    osc.frequency.setValueAtTime(783.99, now + 0.24); // G5

    gain.gain.setValueAtTime(0.001, now);
    gain.gain.linearRampToValueAtTime(0.15, now + 0.03);
    gain.gain.setValueAtTime(0.15, now + 0.30);
    gain.gain.linearRampToValueAtTime(0.001, now + 0.45);

    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.start(now);
    osc.stop(now + 0.48);
  } catch (err) {
    console.warn("Failed to play test tone:", err);
  }
}
