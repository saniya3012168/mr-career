import { useState } from 'react';
import { Bar, BarChart, PolarAngleAxis, PolarGrid, Radar, RadarChart, RadialBar, RadialBarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { api } from '../../lib/api';

const card = { background: '#fff', color: '#0f172a', border: '1px solid #e2e8f0', borderRadius: 16, padding: 20 };
const grid = { display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: 16, marginTop: 16 };
const colorFor = (n) => (n >= 75 ? '#059669' : n >= 50 ? '#d97706' : '#dc2626');

export default function AtsCheck() {
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [name, setName] = useState('');

  async function upload(file) {
    if (!file) return;
    setName(file.name);
    setError('');
    setResult(null);
    setBusy(true);
    const body = new FormData();
    body.append('file', file);
    try {
      setResult(await api('/api/ats/check', { method: 'POST', body, isFormData: true }));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div style={{ padding: 24 }}>
      <h1>ATS Resume Score</h1>
      <p>Upload your resume to see an estimated score. Real hiring systems score differently.</p>
      <label
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => { e.preventDefault(); upload(e.dataTransfer.files[0]); }}
        style={{ ...card, display: 'block', textAlign: 'center', border: '2px dashed #2563eb', cursor: 'pointer' }}
      >
        <b>{busy ? 'Checking…' : 'Click or drop your resume here'}</b>
        <div>{name || 'PDF or DOCX, up to 5 MB'}</div>
        <input type="file" accept=".pdf,.docx" hidden onChange={(e) => { upload(e.target.files[0]); e.target.value = ''; }} />
      </label>
      {error && <p role="alert" style={{ color: '#dc2626' }}>{error}</p>}

      {result && (
        <>
          <div style={grid}>
            <div style={{ ...card, textAlign: 'center' }}>
              <h3>Overall score</h3>
              <ResponsiveContainer width="100%" height={220}>
                <RadialBarChart innerRadius="70%" outerRadius="100%" data={[{ value: result.score }]} startAngle={90} endAngle={-270}>
                  <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
                  <RadialBar dataKey="value" background cornerRadius={10} fill={colorFor(result.score)} />
                  <text x="50%" y="50%" textAnchor="middle" dominantBaseline="middle" fontSize="40" fontWeight="700" fill={colorFor(result.score)}>{result.score}</text>
                </RadialBarChart>
              </ResponsiveContainer>
              <p>{result.words} words · {result.verbs} action words · {result.numbers} measurable results</p>
            </div>
            <div style={card}>
              <h3>Strength by area (%)</h3>
              <ResponsiveContainer width="100%" height={260}>
                <RadarChart data={result.breakdown} outerRadius="65%">
                  <PolarGrid />
                  <PolarAngleAxis dataKey="name" />
                  <Radar dataKey="percent" stroke="#2563eb" fill="#2563eb" fillOpacity={0.4} />
                  <Tooltip />
                </RadarChart>
              </ResponsiveContainer>
            </div>
            <div style={card}>
              <h3>Skills by category</h3>
              <ResponsiveContainer width="100%" height={260}>
                <BarChart data={result.skill_groups} layout="vertical">
                  <XAxis type="number" allowDecimals={false} />
                  <YAxis type="category" dataKey="name" width={110} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#7c3aed" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div style={card}>
              <h3>How to improve</h3>
              {result.tips.length === 0 ? <p>All checks passed.</p> : <ul>{result.tips.map((t) => <li key={t}>{t}</li>)}</ul>}
              <h3>Skills found</h3>
              <p>{result.skills.join(', ') || 'None found'}</p>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
