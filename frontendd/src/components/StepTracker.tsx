import type { StepEvent } from '../api/types';

const STEP_LABELS: Record<string, string> = {
  account_create: 'Creating account',
  login: 'Logging in',
  search_products: 'Searching products',
  scrape_products: 'Scraping products',
  filter_products: 'Filtering results',
  add_to_cart: 'Adding to cart',
  view_cart: 'Viewing cart',
  checkout: 'Checkout',
  payment: 'Processing payment',
  screenshot: 'Taking screenshot',
};

function statusIcon(status: string) {
  switch (status) {
    case 'completed':
      return '\u2713';
    case 'failed':
      return '\u2717';
    case 'started':
      return '\u27F3';
    default:
      return '\u2022';
  }
}

function statusColor(status: string) {
  switch (status) {
    case 'completed':
      return '#059669';
    case 'failed':
      return '#dc2626';
    case 'started':
      return '#2563eb';
    default:
      return '#9ca3af';
  }
}

interface Props {
  steps: StepEvent[];
}

export default function StepTracker({ steps }: Props) {
  // Deduplicate: show latest status per step
  const stepMap = new Map<string, StepEvent>();
  for (const s of steps) {
    stepMap.set(s.step, s);
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      {Array.from(stepMap.entries()).map(([step, event]) => (
        <div
          key={step}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 12,
            padding: '8px 12px',
            borderRadius: 6,
            background: event.status === 'started' ? '#eff6ff' : event.status === 'failed' ? '#fef2f2' : '#f0fdf4',
          }}
        >
          <span style={{
            fontSize: 18,
            fontWeight: 700,
            color: statusColor(event.status),
            width: 24,
            textAlign: 'center',
          }}>
            {statusIcon(event.status)}
          </span>
          <div style={{ flex: 1 }}>
            <div style={{ fontWeight: 600, fontSize: 14 }}>
              {STEP_LABELS[step] || step}
            </div>
            {event.detail && (
              <div style={{ fontSize: 12, color: '#6b7280' }}>{event.detail}</div>
            )}
            {event.error && (
              <div style={{ fontSize: 12, color: '#dc2626' }}>{event.error}</div>
            )}
          </div>
          {event.duration_ms != null && (
            <span style={{ fontSize: 12, color: '#9ca3af' }}>
              {(event.duration_ms / 1000).toFixed(1)}s
            </span>
          )}
        </div>
      ))}
    </div>
  );
}
