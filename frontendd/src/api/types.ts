export interface Product {
  id: string;
  title: string;
  description: string;
  price: number;
  currency: string;
  image_url: string;
  product_url: string;
  source: string;
}

export interface StepEvent {
  step: string;
  status: string;
  detail?: string;
  error?: string | null;
  duration_ms?: number | null;
  timestamp?: string;
}

export interface SearchResponse {
  run_id: string;
  state: string;
  products: Product[];
  selected_product_id?: string | null;
  error?: string | null;
}

export interface PurchaseResponse {
  run_id: string;
  state: string;
  product_count?: number;
  screenshot_url?: string | null;
  confirmation_text?: string | null;
  error?: string | null;
}

export interface SearchRequest {
  query: string;
  min_price?: number | null;
  max_price?: number | null;
  sort_by?: string;
}

export interface PurchaseRequest {
  product_ids: string[];
  name_on_card?: string;
  card_number?: string;
  cvc?: string;
  expiry_month?: string;
  expiry_year?: string;
}

export interface CartItem {
  id: string;
  title: string;
  price: number;
  quantity: number;
  total: number;
  currency: string;
  image_url: string;
}

export interface CartResponse {
  items: CartItem[];
}
