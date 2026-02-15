import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getSearchResults, startPurchase } from '../api/client';
import type { Product, SearchResponse } from '../api/types';
import { useSSE } from '../hooks/useSSE';
import { useCart } from '../context/CartContext';
import ProductCard from '../components/ProductCard';
import StepTracker from '../components/StepTracker';
import ErrorBanner from '../components/ErrorBanner';

export default function ResultsPage() {
  const { runId } = useParams<{ runId: string }>();
  const navigate = useNavigate();
  const { addToCart } = useCart();
  const { steps, isDone, error: sseError } = useSSE(runId ?? null);
  const [results, setResults] = useState<SearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showModal, setShowModal] = useState(false);
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
  const [purchasing, setPurchasing] = useState(false);
  const [addedId, setAddedId] = useState<string | null>(null);

  useEffect(() => {
    if (isDone && runId) {
      getSearchResults(runId)
        .then(setResults)
        .catch((err) => setError(err.message));
    }
  }, [isDone, runId]);

  const handleBuy = (product: Product) => {
    setSelectedProduct(product);
    setShowModal(true);
  };

  const handleAddToCart = async (product: Product) => {
    try {
      await addToCart(product);
      setAddedId(product.id);
      setTimeout(() => setAddedId(null), 2000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Add to cart failed');
    }
  };

  const handlePurchase = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedProduct) return;
    setPurchasing(true);
    setError(null);
    try {
      const form = e.target as HTMLFormElement;
      const formData = new FormData(form);
      const res = await startPurchase({
        product_ids: [selectedProduct.id],
        name_on_card: formData.get('name_on_card') as string || 'Test User',
        card_number: formData.get('card_number') as string || '4100000000000000',
        cvc: formData.get('cvc') as string || '123',
        expiry_month: formData.get('expiry_month') as string || '12',
        expiry_year: formData.get('expiry_year') as string || '2026',
      });
      navigate(`/status/${res.run_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Purchase failed');
      setPurchasing(false);
    }
  };

  return (
    <div style={{ maxWidth: 900, margin: '40px auto', padding: '0 16px' }}>
      <h1 style={{ fontSize: 24, marginBottom: 16 }}>Search Results</h1>

      {(error || sseError) && (
        <ErrorBanner message={error || sseError || 'An error occurred'} onDismiss={() => setError(null)} />
      )}

      {addedId && (
        <div style={{
          background: '#f0fdf4',
          border: '1px solid #86efac',
          borderRadius: 8,
          padding: '12px 16px',
          marginBottom: 16,
          color: '#166534',
        }}>
          Added to cart!
        </div>
      )}

      {!isDone && (
        <div style={{ marginBottom: 24 }}>
          <h2 style={{ fontSize: 16, marginBottom: 12 }}>Progress</h2>
          <StepTracker steps={steps} />
        </div>
      )}

      {results?.products && results.products.length > 0 && (
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))',
          gap: 16,
        }}>
          {results.products.map((product) => (
            <ProductCard
              key={product.id}
              product={product}
              onBuy={handleBuy}
              onAddToCart={handleAddToCart}
              recommended={product.id === results.selected_product_id}
            />
          ))}
        </div>
      )}

      {results && results.products.length === 0 && (
        <p style={{ textAlign: 'center', color: '#6b7280', marginTop: 32 }}>
          No products matched your search criteria.
        </p>
      )}

      {isDone && !results && !error && (
        <p style={{ textAlign: 'center', color: '#6b7280' }}>Loading results...</p>
      )}

      <div style={{ marginTop: 24 }}>
        <button
          onClick={() => navigate('/')}
          style={{
            background: 'none',
            border: '1px solid #d1d5db',
            borderRadius: 6,
            padding: '8px 16px',
            cursor: 'pointer',
          }}
        >
          New Search
        </button>
      </div>

      {/* Payment Info Modal */}
      {showModal && selectedProduct && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000,
        }}>
          <div style={{
            background: '#fff',
            borderRadius: 12,
            padding: 24,
            width: '90%',
            maxWidth: 400,
            boxSizing: 'border-box',
            overflow: 'hidden',
          }}>
            <h2 style={{ margin: '0 0 8px', fontSize: 18 }}>
              Buy: {selectedProduct.title}
            </h2>
            <p style={{ color: '#6b7280', margin: '0 0 16px', fontSize: 14 }}>
              Price: Rs. {Number(selectedProduct.price).toFixed(0)}
            </p>

            <form onSubmit={handlePurchase} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              <input
                type="text"
                name="name_on_card"
                placeholder="Name on Card"
                defaultValue="Test User"
                required
                style={{ padding: '8px 12px', border: '1px solid #d1d5db', borderRadius: 6, boxSizing: 'border-box' }}
              />
              <input
                type="text"
                name="card_number"
                placeholder="Card Number"
                defaultValue="4100000000000000"
                required
                style={{ padding: '8px 12px', border: '1px solid #d1d5db', borderRadius: 6, boxSizing: 'border-box' }}
              />
              <div style={{ display: 'flex', gap: 8 }}>
                <input
                  type="text"
                  name="cvc"
                  placeholder="CVC"
                  defaultValue="123"
                  required
                  style={{ flex: 1, minWidth: 0, padding: '8px 12px', border: '1px solid #d1d5db', borderRadius: 6, boxSizing: 'border-box' }}
                />
                <input
                  type="text"
                  name="expiry_month"
                  placeholder="MM"
                  defaultValue="12"
                  required
                  style={{ flex: 1, minWidth: 0, padding: '8px 12px', border: '1px solid #d1d5db', borderRadius: 6, boxSizing: 'border-box' }}
                />
                <input
                  type="text"
                  name="expiry_year"
                  placeholder="YYYY"
                  defaultValue="2026"
                  required
                  style={{ flex: 1, minWidth: 0, padding: '8px 12px', border: '1px solid #d1d5db', borderRadius: 6, boxSizing: 'border-box' }}
                />
              </div>
              <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  style={{
                    flex: 1,
                    padding: '10px',
                    border: '1px solid #d1d5db',
                    borderRadius: 6,
                    background: '#fff',
                    cursor: 'pointer',
                  }}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={purchasing}
                  style={{
                    flex: 1,
                    padding: '10px',
                    border: 'none',
                    borderRadius: 6,
                    background: purchasing ? '#9ca3af' : '#059669',
                    color: '#fff',
                    fontWeight: 600,
                    cursor: purchasing ? 'not-allowed' : 'pointer',
                  }}
                >
                  {purchasing ? 'Processing...' : 'Confirm Purchase'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
