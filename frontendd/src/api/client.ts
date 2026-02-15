import type {
  SearchRequest,
  SearchResponse,
  PurchaseRequest,
  PurchaseResponse,
  CartResponse,
} from './types';

const BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(url, options);
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`HTTP ${res.status}: ${body}`);
  }
  return res.json();
}

export async function startSearch(
  req: SearchRequest
): Promise<{ run_id: string }> {
  return request(`${BASE}/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });
}

export async function getSearchResults(
  runId: string
): Promise<SearchResponse> {
  return request(`${BASE}/search/${runId}/results`);
}

export async function startPurchase(
  req: PurchaseRequest
): Promise<{ run_id: string }> {
  return request(`${BASE}/purchase`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });
}

export async function getPurchaseStatus(
  runId: string
): Promise<PurchaseResponse> {
  return request(`${BASE}/purchase/${runId}/status`);
}

export async function addToCart(body: {
  product_id: string;
  title: string;
  price: number;
  image_url?: string;
}): Promise<CartResponse> {
  return request(`${BASE}/cart`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

export async function getCart(): Promise<CartResponse> {
  return request(`${BASE}/cart`);
}

export async function removeFromCart(
  productId: string
): Promise<CartResponse> {
  return request(`${BASE}/cart/${productId}`, { method: 'DELETE' });
}

export async function clearCart(): Promise<CartResponse> {
  return request(`${BASE}/cart`, { method: 'DELETE' });
}
