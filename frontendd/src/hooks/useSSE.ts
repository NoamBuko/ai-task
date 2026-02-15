import { useEffect, useRef, useState } from 'react';
import type { StepEvent } from '../api/types';

export function useSSE(runId: string | null) {
  const [steps, setSteps] = useState<StepEvent[]>([]);
  const [isDone, setIsDone] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const sourceRef = useRef<EventSource | null>(null);

  useEffect(() => {
    if (!runId) return;

    setSteps([]);
    setIsDone(false);
    setError(null);

    const es = new EventSource(`/api/events/${runId}`);
    sourceRef.current = es;

    es.addEventListener('step', (e: MessageEvent) => {
      try {
        const data: StepEvent = JSON.parse(e.data);
        if (data.step === 'done') {
          setIsDone(true);
          if (data.error) setError(data.error);
          es.close();
          return;
        }
        setSteps((prev) => [...prev, data]);
      } catch {
        // ignore parse errors
      }
    });

    es.onerror = () => {
      setIsDone(true);
      es.close();
    };

    return () => {
      es.close();
    };
  }, [runId]);

  return { steps, isDone, error };
}
