import { useState } from 'react';
import { api } from '../../lib/api';

const box = { width: '100%', minHeight: 180, padding: 12, marginBottom: 12 };

export default function AtsCheck() {
  const [resume, setResume] = useState('');
  const [job, setJob] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  async function check() {
    setError('');
    setResult(null);
    try {
      setResult(await api('/api/ats/check', { method: 'POST', body: { resume, job } }));
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div style={{ maxWidth: 800, margin: '0 auto', padding: 24 }}>
      <h2>ATS Resume Check</h2>
      <p>This is an estimate. Real company systems score resumes differently.</p>
      <textarea style={box} placeholder="Paste your resume text" value={resume} onChange={(e) => setResume(e.target.value)} />
      <textarea style={box} placeholder="Paste a job description (optional)" value={job} onChange={(e) => setJob(e.target.value)} />
      <button className="btn" onClick={check}>Check score</button>
      {error && <p role="alert">{error}</p>}
      {result && (
        <div>
          <h3>Score: {result.score}/100</h3>
          <ul>{result.tips.map((t) => <li key={t}>{t}</li>)}</ul>
          {result.job_skills_found && (
            <>
              <p><b>Matched skills:</b> {result.matched.join(', ') || 'None'}</p>
              <p><b>Missing skills:</b> {result.missing.join(', ') || 'None'}</p>
            </>
          )}
        </div>
      )}
    </div>
  );
}
