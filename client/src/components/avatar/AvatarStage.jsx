import React, { useEffect, useState, useRef, useCallback } from 'react';
import { Volume2, VolumeX } from 'lucide-react';

/**
 * Free Web Speech TTS hook with mode-specific voice tuning.
 */
export function useSpeech() {
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [muted, setMuted] = useState(() => localStorage.getItem('mrcareer_mute') === '1');

  const toggleMute = () => {
    setMuted((prev) => {
      const next = !prev;
      localStorage.setItem('mrcareer_mute', next ? '1' : '0');
      if (next && 'speechSynthesis' in window) window.speechSynthesis.cancel();
      return next;
    });
  };

  const stop = useCallback(() => {
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    setIsSpeaking(false);
  }, []);

  const speak = useCallback((text, voiceStyle = 'friendly_hr') => {
    if (muted || !text || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const clean = text.replace(/\*\*/g, '').replace(/[•#`]/g, '');
    const u = new SpeechSynthesisUtterance(clean);
    if (voiceStyle === 'strict_tech') { u.rate = 1.05; u.pitch = 0.9; }
    else if (voiceStyle === 'stress') { u.rate = 1.18; u.pitch = 0.85; }
    else { u.rate = 0.98; u.pitch = 1.04; }
    u.onstart = () => setIsSpeaking(true);
    u.onend = () => setIsSpeaking(false);
    u.onerror = () => setIsSpeaking(false);
    window.speechSynthesis.speak(u);
  }, [muted]);

  useEffect(() => () => stop(), [stop]);
  return { speak, stop, isSpeaking, muted, toggleMute };
}

/**
 * Free browser SpeechRecognition hook with clear unsupported fallback.
 */
export function useListen(onTranscript) {
  const SpeechRec = typeof window !== 'undefined' && (window.SpeechRecognition || window.webkitSpeechRecognition);
  const supported = Boolean(SpeechRec);
  const [isListening, setIsListening] = useState(false);
  const [error, setError] = useState('');
  const recRef = useRef(null);

  const start = () => {
    if (!supported) {
      setError('Voice input requires Chrome or Edge. You can type your answer directly.');
      return;
    }
    setError('');
    try {
      const rec = new SpeechRec();
      rec.continuous = true;
      rec.interimResults = true;
      rec.lang = 'en-IN';
      rec.onresult = (e) => {
        let full = '';
        for (let i = 0; i < e.results.length; i++) full += e.results[i][0].transcript + ' ';
        onTranscript(full.trim());
      };
      rec.onerror = (e) => {
        setError(e.error === 'not-allowed' ? 'Microphone access denied. Please enable mic or type.' : 'Speech recognition paused.');
        setIsListening(false);
      };
      rec.onend = () => setIsListening(false);
      recRef.current = rec;
      rec.start();
      setIsListening(true);
    } catch {
      setError('Could not start microphone.');
    }
  };

  const stop = () => {
    try { recRef.current?.stop(); } catch {}
    setIsListening(false);
  };

  return { start, stop, isListening, supported, error };
}

/**
 * Stylized interactive 3D-shaded AI Avatar Stage with 4 Hz lip-sync animation,
 * blinking eyes, pressure-mode color mood, and audio waveform visualizer.
 */
export default function AvatarStage({
  roleLabel = 'AI Career Coach',
  mode = 'friendly_hr',
  isSpeaking = false,
  muted = false,
  onToggleMute,
  compact = false,
}) {
  const [jawOpen, setJawOpen] = useState(0);
  const [blink, setBlink] = useState(false);

  useEffect(() => {
    if (!isSpeaking) { setJawOpen(0); return; }
    let t = 0;
    const iv = setInterval(() => {
      t += 0.12;
      const val = Math.abs(Math.sin(t * Math.PI * 2.1)) * 0.8 + Math.random() * 0.2;
      setJawOpen(val);
    }, 60);
    return () => clearInterval(iv);
  }, [isSpeaking]);

  useEffect(() => {
    const iv = setInterval(() => {
      setBlink(true);
      setTimeout(() => setBlink(false), 140);
    }, 4200);
    return () => clearInterval(iv);
  }, []);

  const palette = {
    friendly_hr: { bg: '#eff6ff', ring: '#2563eb', suit: '#1e3a8a', badge: 'Warm & Encouraging' },
    strict_tech: { bg: '#f0fdfa', ring: '#0d9488', suit: '#0f172a', badge: 'Strict Tech Lead' },
    stress: { bg: '#fef2f2', ring: '#dc2626', suit: '#450a0a', badge: 'High-Pressure Mode' },
  }[mode] || { bg: '#eff6ff', ring: '#2563eb', suit: '#1e3a8a', badge: 'AI Mentor' };

  const size = compact ? 150 : 210;

  return (
    <div
      style={{
        background: palette.bg,
        border: `1px solid ${palette.ring}22`,
        borderRadius: 20,
        padding: compact ? 16 : 24,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 10,
        position: 'relative',
      }}
    >
      {onToggleMute && (
        <button
          className="btn btn-secondary btn-icon btn-sm"
          onClick={onToggleMute}
          title={muted ? 'Unmute voice' : 'Mute voice'}
          style={{ position: 'absolute', top: 12, right: 12 }}
        >
          {muted ? <VolumeX size={15} /> : <Volume2 size={15} />}
        </button>
      )}

      <div style={{ position: 'relative', width: size, height: size, display: 'grid', placeItems: 'center' }}>
        {isSpeaking && <div className="speaking-ring" style={{ borderColor: palette.ring }} />}
        <svg
          className="avatar-float"
          width={size}
          height={size}
          viewBox="0 0 220 220"
          style={{ filter: 'drop-shadow(0 14px 24px rgba(15,23,42,0.12))' }}
        >
          <defs>
            <radialGradient id="skin" cx="45%" cy="38%" r="60%">
              <stop offset="0%" stopColor="#fde0c8" />
              <stop offset="100%" stopColor="#e8b896" />
            </radialGradient>
            <linearGradient id="suit" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stopColor={palette.suit} />
              <stop offset="100%" stopColor="#0f172a" />
            </linearGradient>
          </defs>
          {/* Circle Backdrop */}
          <circle cx="110" cy="110" r="102" fill="#fff" stroke={palette.ring} strokeWidth="3" strokeOpacity="0.28" />
          {/* Shoulders / Suit */}
          <path d="M35 200 C40 156, 75 142, 110 142 C145 142, 180 156, 185 200 Z" fill="url(#suit)" />
          <path d="M96 142 L110 168 L124 142 Z" fill="#f8fafc" />
          <path d="M107 154 L113 154 L115 185 L110 194 L105 185 Z" fill={palette.ring} />
          {/* Neck */}
          <rect x="97" y="122" width="26" height="28" rx="10" fill="#e0ab88" />
          {/* Hair Back */}
          <ellipse cx="110" cy="80" rx="46" ry="44" fill="#1e293b" />
          {/* Head */}
          <ellipse cx="110" cy="88" rx="39" ry="45" fill="url(#skin)" />
          {/* Hair Top */}
          <path d="M71 78 C72 44, 148 44, 149 78 C139 58, 92 58, 71 78 Z" fill="#0f172a" />
          {/* Eyebrows */}
          <rect x="85" y={mode === 'stress' ? 76 : 74} width="16" height="3.2" rx="1.6" fill="#1e293b" transform={mode === 'strict_tech' || mode === 'stress' ? 'rotate(6 93 76)' : undefined} />
          <rect x="119" y={mode === 'stress' ? 76 : 74} width="16" height="3.2" rx="1.6" fill="#1e293b" transform={mode === 'strict_tech' || mode === 'stress' ? 'rotate(-6 127 76)' : undefined} />
          {/* Eyes */}
          <ellipse cx="93" cy="87" rx="4.5" ry={blink ? 0.8 : 4.5} fill="#0f172a" />
          <ellipse cx="127" cy="87" rx="4.5" ry={blink ? 0.8 : 4.5} fill="#0f172a" />
          {!blink && <circle cx="94.5" cy="85.5" r="1.4" fill="#fff" />}
          {!blink && <circle cx="128.5" cy="85.5" r="1.4" fill="#fff" />}
          {/* Sleek Glasses */}
          <rect x="80" y="79" width="26" height="16" rx="5" fill="none" stroke="#334155" strokeWidth="2.2" />
          <rect x="114" y="79" width="26" height="16" rx="5" fill="none" stroke="#334155" strokeWidth="2.2" />
          <line x1="106" y1="87" x2="114" y2="87" stroke="#334155" strokeWidth="2.2" />
          {/* Nose */}
          <path d="M110 92 Q114 102 108 104" fill="none" stroke="#c99371" strokeWidth="2" strokeLinecap="round" />
          {/* Animated Lip-sync Mouth */}
          <ellipse
            cx="110"
            cy="114"
            rx={isSpeaking ? 8 + jawOpen * 3 : 9}
            ry={isSpeaking ? 2.5 + jawOpen * 5.5 : 2.2}
            fill={isSpeaking ? '#7f1d1d' : '#c06d5b'}
            style={{ transition: 'all 0.06s linear' }}
          />
          {!isSpeaking && (
            <path d="M100 113 Q110 120 120 113" fill="none" stroke="#a65242" strokeWidth="2.2" strokeLinecap="round" />
          )}
        </svg>
      </div>

      <div style={{ textAlign: 'center' }}>
        <div style={{ fontWeight: 700, fontSize: '0.96rem', color: '#0f172a' }}>{roleLabel}</div>
        <span className="badge mt-1" style={{ background: '#fff', color: palette.ring, border: `1px solid ${palette.ring}33`, marginTop: 4 }}>
          {isSpeaking ? 'Speaking…' : palette.badge}
        </span>
      </div>
    </div>
  );
}
