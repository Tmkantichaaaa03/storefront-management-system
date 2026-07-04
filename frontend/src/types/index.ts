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