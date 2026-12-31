import React, { useEffect, useState, useRef } from 'react';
import { Send, Mic, MicOff, Sparkles } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import AvatarStage, { useSpeech, useListen } from '../../components/avatar/AvatarStage';
import { Loader } from '../../components/common/UI';

const QUICK_PROMPTS = [
  'How can I improve my resume for my target role?',
  'Which 3 skill gaps should I close first?',
  'Give me a 15-minute interview prep checklist',
  'How do I position myself for a higher CTC?',
];

export default function CoachPage() {
  const { toast } = useAuth();
  const [messages, setMessages] = useState([]);
  const [remaining, setRemaining] = useState(10);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const endRef = useRef(null);

  const speech = useSpeech();
  const listen = useListen((txt) => setInput(txt));

  useEffect(() => {
    api('/api/coach/history')
      .then((d) => {
        setMessages(d.messages || []);
        setRemaining(d.remaining ?? 10);
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const send = async (textOverride) => {
    const msg = (textOverride ?? input).trim();
    if (!msg || sending) return;
    setInput('');
    setMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: 'user', content: msg }]);
    setSending(true);
    try {
      const res = await api('/api/coach/chat', { method: 'POST', body: { message: msg } });
      setMessages((prev) => [...prev, { id: `a-${Date.now()}`, role: 'assistant', content: res.reply }]);
      setRemaining(res.remaining ?? 0);
      speech.speak(res.reply, 'friendly_hr');
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setSending(false);
    }
  };

  if (loading) return <Loader />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>AI Career Coach</h1>
          <p style={{ marginTop: 4 }}>Personalized to your Skill Score, target role, and top skill gaps.</p>
        </div>
        <span className="badge badge-primary mono">{remaining} / 10 messages left today</span>
      </div>

      <div className="grid grid-main-side">
        <div className="card" style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 210px)', minHeight: 460 }}>
          <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 12, paddingRight: 4 }}>
            {messages.length === 0 && (
              <div style={{ textAlign: 'center', margin: 'auto', maxWidth: 420 }}>
                <Sparkles size={28} color="#2563eb" />
                <h3 className="mt-2">Ask anything about your career</h3>
                <p className="mt-2" style={{ fontSize: '0.86rem' }}>Your coach knows your verified skills, score breakdown, and gaps automatically.</p>
                <div className="flex flex-wrap gap-2 mt-4" style={{ justifyContent: 'center' }}>
                  {QUICK_PROMPTS.map((q) => (
                    <button key={q} className="btn btn-secondary btn-sm" onClick={() => send(q)}>{q}</button>
                  ))}
                </div>
              </div>
            )}
            {messages.map((m) => (
              <div key={m.id} className={`chat-bubble ${m.role === 'user' ? 'chat-bubble-user' : 'chat-bubble-other'}`}>
                {m.content.replace(/\*\*/g, '')}
              </div>
            ))}
            {sending && <div className="chat-bubble chat-bubble-other">Thinking…</div>}
            <div ref={endRef} />
          </div>

          <div className="flex gap-2 mt-3" style={{ paddingTop: 12, borderTop: '1px solid #eef2f7' }}>
            <button
              type="button"
              className={`btn btn-icon ${listen.isListening ? 'btn-danger' : 'btn-secondary'}`}
              onClick={listen.isListening ? listen.stop : listen.start}
              title="Voice input"
            >
              {listen.isListening ? <MicOff size={17} /> : <Mic size={17} />}
            </button>
            <input
              className="input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && send()}
              placeholder="Ask about resume tips, skill gaps, interview prep…"
            />
            <button className="btn btn-primary" onClick={() => send()} disabled={sending || !input.trim()}>
              <Send size={15} /> Send
            </button>
          </div>
          {listen.error && <div style={{ fontSize: '0.76rem', color: '#d97706', marginTop: 4 }}>{listen.error}</div>}
          <div style={{ fontSize: '0.72rem', color: '#64748b', marginTop: 6 }}>
            Guidance is AI-assisted and indicative. For high-stakes decisions, book a 1:1 mentor in Consultants.
          </div>
        </div>

        <div className="flex-col gap-4">
          <AvatarStage
            roleLabel="Mr.Career AI Mentor"
            mode="friendly_hr"
            isSpeaking={speech.isSpeaking}
            muted={speech.muted}
            onToggleMute={speech.toggleMute}
          />
          <div className="card">
            <h3 className="mb-2">Quick Prompts</h3>
            <div className="flex-col gap-2">
              {QUICK_PROMPTS.map((q) => (
                <button key={q} className="btn btn-secondary btn-sm" style={{ justifyContent: 'flex-start', textAlign: 'left', whiteSpace: 'normal' }} onClick={() => send(q)}>
                  {q}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
