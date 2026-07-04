export type Role = "seller" | "buyer";

export interface User {
  id: number;
  username: string;
  first_name: string;
  last_name: string;
  email: string;
  role: Role;
  date_joined: string;
}

export interface Product {
  id: number;
  seller: number;
  seller_username: string;
  product_name: string;
  description: string;
  price: string;
  stock: number;
  image: string | null;
  is_in_stock: boolean;
  created_at: string;
  updated_at: string;
}

export interface CartItem {
  id: number;
  product: number;
  product_name: string;
  unit_price: string;
  quantity: number;
  subtotal: string;
}

export interface Cart {
  id: number;
  items: CartItem[];
  total_price: string;
}

export interface OrderItem {
  id: number;
  product: number;
  product_name: string;
  quantity: number;
  price_at_purchase: string;
}

export interface Order {
  id: number;
  status: "pending" | "completed";
  total_price: string;
  created_at: string;
  items: OrderItem[];
}