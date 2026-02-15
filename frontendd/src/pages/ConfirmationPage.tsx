import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getPurchaseStatus } from '../api/client';
import type { PurchaseResponse } from '../api/types';
import ErrorBanner from '../components/ErrorBanner';

export default function ConfirmationPage() {
  const { runId } = useParams<{ runId: string }>();
  const navigate = useNavigate();
  const [result, setResult] = useState<PurchaseResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!runId) return;
    getPurchaseStatus(runId)
      .then(setResult)
      .catch((err) => setError(err.message));
  }, [runId]);

  if (error) {
    return (
      <div style={{ maxWidth: 500, margin: '40px auto', padding: '0 16px' }}>
        <ErrorBanner message={error} />
        <button onClick={() => navigate('/')} style={{ marginTop: 16, padding: '10px 20px', cursor: 'pointer' }}>
          Start Over
        </button>
      </div>
    );
  }

  if (!result) {
    return (
      <div style={{ maxWidth: 500, margin: '40px auto', padding: '0 16px', textAlign: 'center' }}>
        <p>Loading confirmation...</p>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 600, margin: '40px auto', padding: '0 16px' }}>
      <div style={{
        background: result.state === 'success' ? '#f0fdf4' : '#fef2f2',
        border: `1px solid ${result.state === 'success' ? '#86efac' : '#fca5a5'}`,
        borderRadius: 12,
        padding: 24,
        textAlign: 'center',
        marginBottom: 24,
      }}>
        <h1 style={{ fontSize: 24, margin: '0 0 8px' }}>
          {result.state === 'success' ? 'Order Confirmed!' : 'Order Failed'}
        </h1>
        {result.confirmation_text && (
          <p style={{ color: '#059669', fontWeight: 600, margin: 0 }}>
            {result.confirmation_text}
          </p>
        )}
        {result.error && (
          <p style={{ color: '#dc2626', margin: '8px 0 0' }}>{result.error}</p>
        )}
      </div>

      {result.product_count != null && result.product_count > 0 && (
        <div style={{
          border: '1px solid #e5e7eb',
          borderRadius: 8,
          padding: 16,
          marginBottom: 24,
          textAlign: 'center',
        }}>
          <p style={{ margin: 0, fontSize: 16, fontWeight: 600 }}>
            {result.product_count} {result.product_count === 1 ? 'item' : 'items'} purchased
          </p>
        </div>
      )}

      {result.screenshot_url && (
        <div style={{ marginBottom: 24 }}>
          <h2 style={{ fontSize: 16, marginBottom: 8 }}>Payment Screenshot</h2>
          <img
            src={result.screenshot_url}
            alt="Payment confirmation screenshot"
            style={{
              width: '100%',
              border: '1px solid #e5e7eb',
              borderRadius: 8,
            }}
          />
        </div>
      )}

      <button
        onClick={() => navigate('/')}
        style={{
          background: '#2563eb',
          color: '#fff',
          border: 'none',
          borderRadius: 6,
          padding: '12px 24px',
          fontSize: 16,
          fontWeight: 600,
          cursor: 'pointer',
        }}
      >
        Search Again
      </button>
    </div>
  );
}
