import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { startPurchase } from '../api/client';
import ErrorBanner from '../components/ErrorBanner';

export default function CartPage() {
  const navigate = useNavigate();
  const { items, removeFromCart, clearCart, itemCount } = useCart();
  const [error, setError] = useState<string | null>(null);
  const [showModal, setShowModal] = useState(false);
  const [purchasing, setPurchasing] = useState(false);

  const handleCheckout = async (e: React.FormEvent) => {
    e.preventDefault();
    setPurchasing(true);
    setError(null);
    try {
      const form = e.target as HTMLFormElement;
      const formData = new FormData(form);
      const res = await startPurchase({
        product_ids: items.map((item) => item.id),
        name_on_card: formData.get('name_on_card') as string || 'Test User',
        card_number: formData.get('card_number') as string || '4100000000000000',
        cvc: formData.get('cvc') as string || '123',
        expiry_month: formData.get('expiry_month') as string || '12',
        expiry_year: formData.get('expiry_year') as string || '2026',
      });
      await clearCart();
      navigate(`/status/${res.run_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Checkout failed');
      setPurchasing(false);
    }
  };

  return (
    <div style={{ maxWidth: 700, margin: '40px auto', padding: '0 16px' }}>
      <h1 style={{ fontSize: 24, marginBottom: 16 }}>Shopping Cart</h1>

      {error && (
        <ErrorBanner message={error} onDismiss={() => setError(null)} />
      )}

      {items.length > 0 ? (
        <>
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid #e5e7eb', textAlign: 'left' }}>
                <th style={{ padding: '8px 12px' }}>Product</th>
                <th style={{ padding: '8px 12px' }}>Price</th>
                <th style={{ padding: '8px 12px' }}>Qty</th>
                <th style={{ padding: '8px 12px' }}>Total</th>
                <th style={{ padding: '8px 12px' }}></th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id} style={{ borderBottom: '1px solid #e5e7eb' }}>
                  <td style={{ padding: '12px', display: 'flex', alignItems: 'center', gap: 10 }}>
                    {item.image_url && (
                      <img src={item.image_url} alt={item.title} style={{ width: 40, height: 40, objectFit: 'contain', borderRadius: 4 }} />
                    )}
                    {item.title}
                  </td>
                  <td style={{ padding: '12px', color: '#059669', fontWeight: 600 }}>
                    Rs. {Number(item.price).toFixed(0)}
                  </td>
                  <td style={{ padding: '12px' }}>{item.quantity}</td>
                  <td style={{ padding: '12px', fontWeight: 600 }}>
                    Rs. {Number(item.total).toFixed(0)}
                  </td>
                  <td style={{ padding: '12px' }}>
                    <button
                      onClick={() => removeFromCart(item.id)}
                      style={{
                        background: 'none',
                        border: '1px solid #ef4444',
                        color: '#ef4444',
                        borderRadius: 4,
                        padding: '4px 10px',
                        cursor: 'pointer',
                        fontSize: 13,
                      }}
                    >
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <div style={{ display: 'flex', gap: 12, marginTop: 24 }}>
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
              Continue Shopping
            </button>
            <button
              onClick={() => setShowModal(true)}
              style={{
                background: '#059669',
                color: '#fff',
                border: 'none',
                borderRadius: 6,
                padding: '8px 20px',
                cursor: 'pointer',
                fontWeight: 600,
              }}
            >
              Proceed to Checkout ({itemCount} {itemCount === 1 ? 'item' : 'items'})
            </button>
          </div>
        </>
      ) : (
        <div style={{ textAlign: 'center', marginTop: 32 }}>
          <p style={{ color: '#6b7280' }}>Your cart is empty.</p>
          <button
            onClick={() => navigate('/')}
            style={{
              marginTop: 12,
              background: '#2563eb',
              color: '#fff',
              border: 'none',
              borderRadius: 6,
              padding: '8px 20px',
              cursor: 'pointer',
              fontWeight: 600,
            }}
          >
            Start Shopping
          </button>
        </div>
      )}

      {/* Payment Modal */}
      {showModal && (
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
              Checkout ({itemCount} {itemCount === 1 ? 'item' : 'items'})
            </h2>
            <p style={{ color: '#6b7280', margin: '0 0 16px', fontSize: 14 }}>
              Total: Rs. {items.reduce((sum, i) => sum + Number(i.total), 0).toFixed(0)}
            </p>

            <form onSubmit={handleCheckout} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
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
