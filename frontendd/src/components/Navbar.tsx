import { Link } from 'react-router-dom';
import { useCart } from '../context/CartContext';

export default function Navbar() {
  const { itemCount } = useCart();

  return (
    <nav style={{
      display: 'flex',
      justifyContent: 'space-between',
      alignItems: 'center',
      padding: '12px 24px',
      background: '#fff',
      borderBottom: '1px solid #e5e7eb',
    }}>
      <Link to="/" style={{ textDecoration: 'none', color: '#111827', fontWeight: 700, fontSize: 18 }}>
        Product Search
      </Link>
      <Link to="/cart" style={{
        textDecoration: 'none',
        color: '#111827',
        display: 'flex',
        alignItems: 'center',
        gap: 6,
        fontWeight: 500,
        fontSize: 15,
      }}>
        Cart
        {itemCount > 0 && (
          <span style={{
            background: '#059669',
            color: '#fff',
            borderRadius: '50%',
            width: 22,
            height: 22,
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 12,
            fontWeight: 700,
          }}>
            {itemCount}
          </span>
        )}
      </Link>
    </nav>
  );
}
