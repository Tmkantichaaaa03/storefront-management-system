import { useState, useEffect } from "react";
import { useParams, useNavigate, Link } from "react-router-dom";
import apiClient from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Product } from "../types";

function ProductDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [product, setProduct] = useState<Product | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [quantity, setQuantity] = useState(1);
  const [isAdding, setIsAdding] = useState(false);
  const [cartError, setCartError] = useState("");

  useEffect(() => {
    const fetchProduct = async () => {
      setIsLoading(true);
      setError("");
      try {
        const response = await apiClient.get<Product>(`/products/${id}/`);
        setProduct(response.data);
      } catch {
        setError("Product not found.");
      } finally {
        setIsLoading(false);
      }
    };

    fetchProduct();
  }, [id]);

  const decreaseQuantity = () => {
    setQuantity((q) => Math.max(1, q - 1));
  };

  const increaseQuantity = () => {
    if (!product) return;
    setQuantity((q) => Math.min(product.stock, q + 1));
  };

  const handleAddToCart = async () => {
    if (!product) return;

    setCartError("");
    setIsAdding(true);
    try {
      await apiClient.post("/orders/cart/items/", {
        product_id: product.id,
        quantity,
      });
      navigate("/products");
    } catch (err: any) {
      const message = err.response?.data?.detail || "Failed to add to cart.";
      setCartError(message);
      setIsAdding(false);
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-100 p-6">
        <p>Loading...</p>
      </div>
    );
  }

  if (error || !product) {
    return (
      <div className="min-h-screen bg-slate-100 p-6">
        <p className="text-red-600 mb-4">{error || "Product not found."}</p>
        <button
          onClick={() => navigate("/products")}
          className="text-blue-600 hover:underline"
        >
          ← Back to Products
        </button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-100 p-6">
      <div className="max-w-3xl mx-auto">
        <Link to="/products" className="text-blue-600 hover:underline block mb-4">
          ← Back to Products
        </Link>

        <div className="bg-white rounded-lg shadow-sm p-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {product.image ? (
              <img
                src={product.image}
                alt={product.product_name}
                className="w-full h-72 object-cover rounded"
              />
            ) : (
              <div className="w-full h-72 bg-gray-200 rounded flex items-center justify-center text-gray-400">
                No image available
              </div>
            )}

            <div className="flex flex-col">
              <h1 className="text-2xl font-bold mb-1">{product.product_name}</h1>
              <p className="text-sm text-gray-500 mb-4">
                Sold by {product.seller_username}
              </p>

              <p className="text-blue-600 font-bold text-3xl mb-3">
                ฿{product.price}
              </p>

              <p
                className={`text-sm font-medium mb-4 ${
                  product.is_in_stock ? "text-green-600" : "text-red-600"
                }`}
              >
                {product.is_in_stock
                  ? `${product.stock} item(s) in stock`
                  : "Out of stock"}
              </p>

              <div className="mb-6">
                <h2 className="font-semibold mb-1">Description</h2>
                <p className="text-gray-700 whitespace-pre-wrap">
                  {product.description}
                </p>
              </div>

              {cartError && (
                <p className="bg-red-50 text-red-700 p-3 rounded mb-4">
                  {cartError}
                </p>
              )}

              {user?.role === "buyer" && product.is_in_stock && (
                <div className="mt-auto">
                  <div className="flex items-center gap-3 mb-3">
                    <span className="text-sm font-medium">Quantity:</span>
                    <button
                      onClick={decreaseQuantity}
                      disabled={quantity <= 1}
                      className="w-8 h-8 border border-gray-300 rounded hover:bg-gray-100 disabled:opacity-50"
                    >
                      −
                    </button>
                    <span className="w-10 text-center">{quantity}</span>
                    <button
                      onClick={increaseQuantity}
                      disabled={quantity >= product.stock}
                      className="w-8 h-8 border border-gray-300 rounded hover:bg-gray-100 disabled:opacity-50"
                    >
                      +
                    </button>
                  </div>

                  <button
                    onClick={handleAddToCart}
                    disabled={isAdding}
                    className="w-full bg-slate-700 text-white px-4 py-2 rounded hover:bg-slate-800 disabled:opacity-50"
                  >
                    {isAdding ? "Adding..." : "Add to Cart"}
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ProductDetailPage;