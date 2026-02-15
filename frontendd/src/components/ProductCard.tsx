import type { Product } from '../api/types';

interface Props {
  product: Product;
  onBuy: (product: Product) => void;
  onAddToCart?: (product: Product) => void;
  recommended?: boolean;
}

export default function ProductCard({ product, onBuy, onAddToCart, recommended }: Props) {
  return (
    <div style={{
      border: recommended ? '2px solid #059669' : '1px solid #e5e7eb',
      borderRadius: 8,
      padding: 16,
      display: 'flex',
      flexDirection: 'column',
      gap: 8,
      background: recommended ? '#f0fdf4' : '#fff',
    }}>
      {recommended && (
        <span style={{
          alignSelf: 'flex-start',
          background: '#059669',
          color: '#fff',
          fontSize: 11,
          fontWeight: 700,
          padding: '2px 8px',
          borderRadius: 4,
        }}>
          Best Price
        </span>
      )}
      {product.image_url && (
        <img
          src={product.image_url}
          alt={product.title}
          style={{ width: '100%', height: 160, objectFit: 'contain', borderRadius: 4 }}
        />
      )}
      <h3 style={{ margin: 0, fontSize: 16 }}>{product.title}</h3>
      {product.description && (
        <p style={{ margin: 0, fontSize: 13, color: '#6b7280', lineHeight: 1.4 }}>
          {product.description}
        </p>
      )}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 'auto' }}>
        <span style={{ fontWeight: 700, fontSize: 18, color: '#059669' }}>
          Rs. {Number(product.price).toFixed(0)}
        </span>
        <div style={{ display: 'flex', gap: 6 }}>
          {onAddToCart && (
            <button
              onClick={() => onAddToCart(product)}
              style={{
                background: '#f59e0b',
                color: '#fff',
                border: 'none',
                borderRadius: 6,
                padding: '8px 12px',
                cursor: 'pointer',
                fontWeight: 600,
                fontSize: 13,
              }}
            >
              Add to Cart
            </button>
          )}
          <button
            onClick={() => onBuy(product)}
            style={{
              background: '#2563eb',
              color: '#fff',
              border: 'none',
              borderRadius: 6,
              padding: '8px 12px',
              cursor: 'pointer',
              fontWeight: 600,
              fontSize: 13,
            }}
          >
            Buy
          </button>
        </div>
      </div>
    </div>
  );
}
