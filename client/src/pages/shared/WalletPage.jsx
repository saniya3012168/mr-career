import React, { useEffect, useState } from 'react';
import { Wallet, Plus, ArrowUpRight, ArrowDownLeft, RotateCcw } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../context/AuthContext';
import { Loader } from '../../components/common/UI';
import { formatINR, formatDateTime } from '../../lib/format';

export default function WalletPage() {
  const { refreshMe, toast } = useAuth();
  const [data, setData] = useState(null);
  const [customAmt, setCustomAmt] = useState('');
  const [busy, setBusy] = useState(false);

  const load = () => api('/api/wallet').then(setData);
  useEffect(() => { load(); }, []);

  const recharge = async (amount) => {
    setBusy(true);
    try {
      const res = await api('/api/wallet/recharge', { method: 'POST', body: { amount: Number(amount) } });
      await load();
      await refreshMe();
      setCustomAmt('');
      toast(`Credited ${formatINR(res.credited)}! (Ref: ${res.reference})`, 'success');
    } catch (err) {
      toast(err.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  if (!data) return <Loader />;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1>Wallet &amp; Credits</h1>
          <p style={{ marginTop: 4 }}>Instant INR balance for per-minute consultations and scheduled mentor slots.</p>
        </div>
      </div>

      <div className="grid grid-main-side mb-4">
        <div className="card">
          <h3 className="mb-3">Recharge Packs</h3>
          <div className="grid grid-2">
            {(data.packs || []).map((p) => (
              <div key={p.id} className="card card-tight card-hover flex justify-between items-center">
                <div>
                  <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#2563eb' }}>{p.label}</div>
                  <div className="stat-value mono" style={{ fontSize: '1.45rem', marginTop: 2 }}>{formatINR(p.amount)}</div>
                  {p.tag && <span className="badge badge-emerald mt-1">{p.tag}</span>}
                </div>
                <button className="btn btn-primary btn-sm" disabled={busy} onClick={() => recharge(p.amount)}>
                  <Plus size={14} /> Add
                </button>
              </div>
            ))}
          </div>
          <div className="flex gap-2 mt-4">
            <input type="number" className="input mono" placeholder="Custom amount (₹50 – ₹50,000)" value={customAmt} onChange={(e) => setCustomAmt(e.target.value)} />
            <button className="btn btn-dark" disabled={busy || !customAmt} onClick={() => recharge(customAmt)}>Recharge</button>
          </div>
          <p style={{ fontSize: '0.76rem', color: '#64748b', marginTop: 10 }}>
            {data.razorpay_enabled ? 'Razorpay live checkout enabled.' : 'Running in instant simulated recharge mode. Connect Razorpay keys in .env anytime for live payments.'}
          </p>
        </div>

        <div className="card card-dark flex-col justify-between" style={{ padding: 26 }}>
          <div>
            <div style={{ fontSize: '0.76rem', textTransform: 'uppercase', letterSpacing: '0.07em', color: '#94a3b8', fontWeight: 700, display: 'flex', alignItems: 'center', gap: 6 }}>
              <Wallet size={14} color="#60a5fa" /> Available Balance
            </div>
            <div className="mono" style={{ fontSize: '2.6rem', fontWeight: 800, color: '#fff', marginTop: 10 }}>
              {formatINR(data.wallet?.balance || 0)}
            </div>
            <p style={{ fontSize: '0.82rem', marginTop: 8 }}>Unused instant-session holds are refunded automatically when sessions finish.</p>
          </div>
        </div>
      </div>

      <div className="card">
        <h3 className="mb-3">Transaction Ledger</h3>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr><th>Date</th><th>Description</th><th>Type</th><th>Reference</th><th style={{ textAlign: 'right' }}>Amount</th></tr>
            </thead>
            <tbody>
              {(data.transactions || []).length === 0 ? (
                <tr><td colSpan={5} style={{ textAlign: 'center', color: '#64748b' }}>No transactions yet.</td></tr>
              ) : data.transactions.map((tx) => (
                <tr key={tx.id}>
                  <td style={{ whiteSpace: 'nowrap', fontSize: '0.8rem', color: '#64748b' }}>{formatDateTime(tx.created_at)}</td>
                  <td style={{ fontWeight: 500 }}>{tx.description}</td>
                  <td>
                    <span className={`badge ${tx.type === 'credit' ? 'badge-emerald' : tx.type === 'refund' ? 'badge-primary' : 'badge-neutral'}`}>
                      {tx.type === 'credit' ? <ArrowDownLeft size={12} /> : tx.type === 'refund' ? <RotateCcw size={12} /> : <ArrowUpRight size={12} />} {tx.type}
                    </span>
                  </td>
                  <td className="mono" style={{ fontSize: '0.78rem', color: '#64748b' }}>{tx.reference_id?.slice(0, 12)}</td>
                  <td className="mono" style={{ textAlign: 'right', fontWeight: 700, color: tx.type === 'debit' ? '#dc2626' : '#059669' }}>
                    {tx.type === 'debit' ? '-' : '+'}{formatINR(tx.amount)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
