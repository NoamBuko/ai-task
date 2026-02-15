import { createContext, useContext, useEffect, useState, useCallback } from 'react';
import type { ReactNode } from 'react';
import type { CartItem, Product } from '../api/types';
import * as api from '../api/client';

interface CartContextValue {
  items: CartItem[];
  addToCart: (product: Product) => Promise<void>;
  removeFromCart: (productId: string) => Promise<void>;
  clearCart: () => Promise<void>;
  itemCount: number;
}

const CartContext = createContext<CartContextValue | null>(null);

export function CartProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<CartItem[]>([]);

  useEffect(() => {
    api.getCart().then((res) => setItems(res.items)).catch(() => {});
  }, []);

  const addToCart = useCallback(async (product: Product) => {
    const res = await api.addToCart({
      product_id: product.id,
      title: product.title,
      price: product.price,
      image_url: product.image_url,
    });
    setItems(res.items);
  }, []);

  const removeFromCart = useCallback(async (productId: string) => {
    const res = await api.removeFromCart(productId);
    setItems(res.items);
  }, []);

  const clearCart = useCallback(async () => {
    await api.clearCart();
    setItems([]);
  }, []);

  const itemCount = items.reduce((sum, item) => sum + item.quantity, 0);

  return (
    <CartContext.Provider value={{ items, addToCart, removeFromCart, clearCart, itemCount }}>
      {children}
    </CartContext.Provider>
  );
}

export function useCart(): CartContextValue {
  const ctx = useContext(CartContext);
  if (!ctx) throw new Error('useCart must be used within CartProvider');
  return ctx;
}
