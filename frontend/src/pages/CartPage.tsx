import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import apiClient from "../api/client";
import { Cart } from "../types";

function CartPage() {
  const navigate = useNavigate();
  const [cart, setCart] = useState<Cart | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [isCheckingOut, setIsCheckingOut] = useState(false);

  const fetchCart = async () => {
    setIsLoading(true);
    try {
      const response = await apiClient.get<Cart>("/orders/cart/");
      setCart(response.data);
    } catch {
      setError("Failed to load cart.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchCart();
  }, []);

  const handleRemoveItem = async (itemId: number) => {
    try {
      await apiClient.delete(`/orders/cart/items/${itemId}/`);
      fetchCart();
    } catch {
      setError("Failed to remove item.");
    }
  };

  const handleCheckout = async () => {
    setError("");
    setIsCheckingOut(true);
    try {
      await apiClient.post("/orders/checkout/");
      navigate("/orders");
    } catch (err: any) {
      const data = err.response?.data;
      const message = data?.detail || "Checkout failed.";
      setError(message);
    } finally {
      setIsCheckingOut(false);
    }
  };

  if (isLoading) return <div className="p-6 text-center">Loading...</div>;

  return (
    <div className="min-h-screen bg-slate-100 p-6">
      <div className="max-w-3xl mx-auto">
        
        <Link to="/products" className="text-blue-600 hover:underline block mb-4">
          ← Back to Products
        </Link>

        <h1 className="text-2xl font-bold mb-6">Your Cart</h1>

        {error && (
          <p className="text-red-600 bg-red-50 p-3 rounded mb-4">{error}</p>
        )}

        {!cart || cart.items.length === 0 ? (
          <p className="text-gray-500">Your cart is empty.</p>
        ) : (
          <div className="bg-white rounded-lg shadow-sm p-4">
            {cart.items.map((item) => (
              <div
                key={item.id}
                className="flex justify-between items-center py-3 border-b last:border-b-0"
              >
                <div>
                  <p className="font-medium">{item.product_name}</p>
                  <p className="text-sm text-gray-500">
                    ฿{item.unit_price} x {item.quantity}
                  </p>
                </div>
                <div className="flex items-center gap-4">
                  <p className="font-semibold">฿{item.subtotal}</p>
                  <button
                    onClick={() => handleRemoveItem(item.id)}
                    className="text-red-600 text-sm hover:underline"
                  >
                    Remove
                  </button>
                </div>
              </div>
            ))}

            <div className="flex justify-between items-center pt-4 mt-2 border-t">
              <p className="text-lg font-bold">Total: ฿{cart.total_price}</p>
              <button
                onClick={handleCheckout}
                disabled={isCheckingOut}
                className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 disabled:opacity-50"
              >
                {isCheckingOut ? "Processing..." : "Checkout"}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default CartPage;