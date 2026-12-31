export function formatINR(amount) {
  const n = Number(amount || 0);
  return '₹' + n.toLocaleString('en-IN');
}

export function formatDateTime(iso) {
  if (!iso) return '—';
  try {
    const d = new Date(iso);
    return d.toLocaleString('en-IN', {
      day: '2-digit', month: 'short', year: 'numeric',
      hour: '2-digit', minute: '2-digit',
    });
  } catch {
    return iso;
  }
}

export function formatDate(iso) {
  if (!iso) return '—';
  try {
    return new Date(iso).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
  } catch {
    return iso;
  }
}

export function scoreColor(score) {
  if (score >= 650) return '#059669';
  if (score >= 420) return '#2563eb';
  if (score >= 280) return '#d97706';
  return '#dc2626';
}

export function verifiedLabel(level) {
  const map = {
    0: { text: 'Claimed', cls: 'badge-neutral' },
    1: { text: 'Quiz Verified', cls: 'badge-primary' },
    2: { text: 'Code Verified', cls: 'badge-teal' },
    3: { text: 'Fully Verified', cls: 'badge-emerald' },
  };
  return map[Number(level) || 0] || map[0];
}
