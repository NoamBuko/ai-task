import { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useSSE } from '../hooks/useSSE';
import StepTracker from '../components/StepTracker';
import ErrorBanner from '../components/ErrorBanner';

export default function StatusPage() {
  const { runId } = useParams<{ runId: string }>();
  const navigate = useNavigate();
  const { steps, isDone, error } = useSSE(runId ?? null);

  useEffect(() => {
    if (isDone && !error && runId) {
      navigate(`/confirmation/${runId}`);
    }
  }, [isDone, error, runId, navigate]);

  return (
    <div style={{ maxWidth: 500, margin: '40px auto', padding: '0 16px' }}>
      <h1 style={{ fontSize: 24, marginBottom: 8 }}>Purchase in Progress</h1>
      <p style={{ color: '#6b7280', marginBottom: 24 }}>
        Automating the checkout process...
      </p>

      {error && <ErrorBanner message={error} />}

      <StepTracker steps={steps} />

      {error && (
        <div style={{ marginTop: 24 }}>
          <button
            onClick={() => navigate('/')}
            style={{
              background: '#2563eb',
              color: '#fff',
              border: 'none',
              borderRadius: 6,
              padding: '10px 20px',
              cursor: 'pointer',
              fontWeight: 600,
            }}
          >
            Start Over
          </button>
        </div>
      )}
    </div>
  );
}
