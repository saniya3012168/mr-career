import React, { useEffect, useState } from 'react';
import { FileUp, Plus, Save, Lock, Trash2, Sparkles, CheckCircle2 } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader } from '../../components/common/UI';
import { verifiedLabel } from '../../lib/format';

export default function ResumeAndSkills() {
  const { toast } = useAuth();
  const [resume, setResume] = useState(null);
  const [resumeText, setResumeText] = useState('');
  const [mySkills, setMySkills] = useState([]);
  const [catalog, setCatalog] = useState([]);
  const [searchSkill, setSearchSkill] = useState('');
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);

  const loadAll = () =>
    Promise.all([api('/api/resume/latest'), api('/api/skills/me'), api('/api/skills/catalog')])
      .then(([r, ms, cat]) => {
        setResume(r.resume);
        setResumeText(r.resume?.raw_text || '');
        setMySkills(ms.skills || []);
        setCatalog(cat.skills || []);
      })
      .finally(() => setLoading(false));

  useEffect(() => { loadAll(); }, []);

  const handleFile = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.size > 5 * 1024 * 1024) {
      toast('File exceeds 5 MB limit.', 'error');
      return;
    }
    setUploading(true);
    try {
      const fd = new FormData();
      fd.append('file', file);
      const data = await api('/api/resume/upload', { method: 'POST', body: fd, isFormData: true });
      toast(`Parsed! Extracted ${data.extracted_skills.length} skills. Score: ${data.score.total}/900`, 'success');
      await loadAll();
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleSaveTextAndExtract = async () => {
    setUploading(true);
    try {
      const data = await api('/api/resume/upload', { method: 'POST', body: { raw_text: resumeText, file_name: resume?.file_name || 'resume_text.txt' } });
      toast(`Updated & extracted ${data.extracted_skills.length} skills! Score: ${data.score.total}/900`, 'success');
      await loadAll();
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setUploading(false);
    }
  };

  const addSkill = (sk) => {
    if (mySkills.some((m) => m.skill_id === sk.id)) return;
    setMySkills([...mySkills, { skill_id: sk.id, name: sk.name, category: sk.category, level: 3, verified_level: 0 }]);
    setSearchSkill('');
  };

  const removeSkill = (sid) => setMySkills(mySkills.filter((m) => m.skill_id !== sid));
  const changeLevel = (sid, lvl) => setMySkills(mySkills.map((m) => (m.skill_id === sid ? { ...m, level: Number(lvl) } : m)));

  const saveSkills = async () => {
    setSaving(true);
    try {
      const data = await api('/api/skills/me', {
        method: 'PUT',
        body: { skills: mySkills.map((s) => ({ skill_id: s.skill_id, level: s.level })), replace: true },
      });
      toast(`Skills saved! Updated Score: ${data.score.total}/900`, 'success');
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <Loader />;

  const suggestions = searchSkill.trim()
    ? catalog.filter((s) => s.name.toLowerCase().includes(searchSkill.toLowerCase()) && !mySkills.some((m) => m.skill_id === s.id)).slice(0, 8)
    : [];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Resume Upload &amp; Skill Review</h1>
          <p style={{ marginTop: 4 }}>Upload your PDF/DOCX or edit parsed text to extract and verify your technical profile.</p>
        </div>
        <span className="badge badge-emerald" style={{ padding: '7px 12px' }}>
          <Lock size={13} /> Private to you — never visible to Admin
        </span>
      </div>

      <div className="grid grid-2">
        {/* Upload & Editable Text */}
        <div className="card flex-col gap-3">
          <div className="flex justify-between items-center">
            <h3>1. Resume Document (Max 5 MB)</h3>
            <label className="btn btn-primary btn-sm" style={{ cursor: 'pointer' }}>
              <FileUp size={15} /> {uploading ? 'Parsing…' : 'Upload PDF / DOCX'}
              <input type="file" accept=".pdf,.docx,.txt,.md" hidden onChange={handleFile} disabled={uploading} />
            </label>
          </div>
          {resume && (
            <div style={{ fontSize: '0.8rem', color: '#059669', display: 'flex', alignItems: 'center', gap: 6 }}>
              <CheckCircle2 size={14} /> Active file: <strong>{resume.file_name}</strong>
            </div>
          )}
          <div className="field">
            <label htmlFor="resume-raw-text">Extracted / Editable Resume Text</label>
            <textarea
              id="resume-raw-text"
              className="textarea"
              style={{ minHeight: 280, fontFamily: 'var(--font-mono)', fontSize: '0.82rem' }}
              value={resumeText}
              onChange={(e) => setResumeText(e.target.value)}
              placeholder="Paste your resume text here or upload a PDF/DOCX above…"
            />
          </div>
          <button className="btn btn-dark" onClick={handleSaveTextAndExtract} disabled={uploading || !resumeText.trim()}>
            <Sparkles size={15} /> {uploading ? 'Extracting…' : 'Save & Re-Extract Skills'}
          </button>
        </div>

        {/* Interactive Skill Editor */}
        <div className="card flex-col gap-3">
          <div className="flex justify-between items-center">
            <h3>2. Your Skills ({mySkills.length})</h3>
            <button className="btn btn-emerald btn-sm" onClick={saveSkills} disabled={saving}>
              <Save size={14} /> {saving ? 'Saving…' : 'Save Skills'}
            </button>
          </div>

          <div style={{ position: 'relative' }}>
            <input
              className="input"
              placeholder="Search to add a skill (e.g., Docker, Redis, PyTorch)…"
              value={searchSkill}
              onChange={(e) => setSearchSkill(e.target.value)}
            />
            {suggestions.length > 0 && (
              <div className="card" style={{ position: 'absolute', left: 0, right: 0, top: '105%', zIndex: 20, padding: 6, boxShadow: 'var(--shadow-md)' }}>
                {suggestions.map((sk) => (
                  <button
                    key={sk.id}
                    type="button"
                    className="btn btn-ghost btn-sm"
                    style={{ width: '100%', justifyContent: 'space-between' }}
                    onClick={() => addSkill(sk)}
                  >
                    <span><Plus size={13} /> {sk.name}</span>
                    <span className="badge badge-neutral">{sk.category}</span>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 340, overflowY: 'auto', paddingRight: 4 }}>
            {mySkills.length === 0 ? (
              <p style={{ padding: 20, textAlign: 'center', fontSize: '0.88rem' }}>No skills yet. Upload a resume or search above.</p>
            ) : mySkills.map((sk) => {
              const vl = verifiedLabel(sk.verified_level);
              return (
                <div key={sk.skill_id} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10, padding: '8px 10px', borderRadius: 10, background: '#f8fafc', border: '1px solid #e3e8f2' }}>
                  <div style={{ minWidth: 0 }}>
                    <div className="flex items-center gap-2 flex-wrap">
                      <strong style={{ fontSize: '0.88rem' }}>{sk.name}</strong>
                      <span className={`badge ${vl.cls}`}>{vl.text}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <select className="select" style={{ width: 'auto', padding: '4px 8px', fontSize: '0.8rem' }} value={sk.level} onChange={(e) => changeLevel(sk.skill_id, e.target.value)}>
                      {[1, 2, 3, 4, 5].map((l) => <option key={l} value={l}>Lvl {l}/5</option>)}
                    </select>
                    <button className="btn btn-ghost btn-sm" style={{ color: '#dc2626' }} onClick={() => removeSkill(sk.skill_id)} aria-label="Remove skill">
                      <Trash2 size={14} />
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
