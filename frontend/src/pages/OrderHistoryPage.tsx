import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import apiClient from "../api/client";
import { Order } from "../types";

function OrderHistoryPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchOrders = async () => {
      try {
        const response = await apiClient.get<Order[]>("/orders/");
        setOrders(response.data);
      } catch {
        setError("Failed to load order history.");
      } finally {
        setIsLoading(false);
      }
    };

    fetchOrders();
  }, []);

  if (isLoading) return <div className="p-6 text-center">Loading...</div>;

  return (
    <div className="min-h-screen bg-slate-100 p-6">
      <div className="max-w-3xl mx-auto">
        
        <Link to="/products" className="text-blue-600 hover:underline block mb-4">
          ← Back to Products
        </Link>

        <h1 className="text-2xl font-bold mb-6">Order History</h1>

        {error && <p className="text-red-600">{error}</p>}

        {!isLoading && orders.length === 0 && (
          <p className="text-gray-500">You haven't placed any orders yet.</p>
        )}

        <div className="space-y-4">
          {orders.map((order) => (
            <div key={order.id} className="bg-white rounded-lg shadow-sm p-4">
              <div className="flex justify-between items-center mb-3 pb-3 border-b">
                <div>
                  <p className="font-semibold">Order #{order.id}</p>
                  <p className="text-sm text-gray-500">
                    {new Date(order.created_at).toLocaleString()}
                  </p>
                </div>
                <span className="text-sm bg-green-100 text-green-700 px-2 py-1 rounded">
                  {order.status}
                </span>
              </div>

              {order.items.map((item) => (
                <div
                  key={item.id}
                  className="flex justify-between text-sm py-1"
                >
                  <span>
                    {item.product_name} x {item.quantity}
                  </span>
                  <span>฿{item.price_at_purchase}</span>
                </div>
              ))}

              <div className="flex justify-between font-bold pt-2 mt-2 border-t">
                <span>Total</span>
                <span>฿{order.total_price}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default OrderHistoryPage;