import { useState, useEffect, SubmitEvent } from "react";
import { Link } from "react-router-dom";
import apiClient from "../api/client";
import { useAuth } from "../context/AuthContext";
import { Product } from "../types";

function ProductListPage() {
  const { user, isLoading: authLoading } = useAuth();
  const [products, setProducts] = useState<Product[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [addingId, setAddingId] = useState<number | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [cartMessage, setCartMessage] = useState("");

  const [search, setSearch] = useState("");
  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");

  const fetchProducts = async () => {
    setIsLoading(true);
    setError("");

    try {
      const response = await apiClient.get("/products/", {
        params: {
          search: search || undefined,
          min_price: minPrice || undefined,
          max_price: maxPrice || undefined,
          seller: user?.role === "seller" ? user.id : undefined,
        },
      });

      const data = response.data;
      setProducts(Array.isArray(data) ? data : data.results);
    } catch {
      setError("Failed to load products.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (authLoading) return;
    fetchProducts();
  }, [authLoading, user]);

  const handleFilterSubmit = (e: SubmitEvent<HTMLFormElement>) => {
    e.preventDefault();
    fetchProducts();
  };

  const handleAddToCart = async (productId: number) => {
    setCartMessage("");
    setAddingId(productId);
    try {
      await apiClient.post("/orders/cart/items/", {
        product_id: productId,
        quantity: 1,
      });
      setCartMessage("Added to cart!");
    } catch (err: any) {
      const message = err.response?.data?.detail || "Failed to add to cart.";
      setCartMessage(message);
    } finally {
      setAddingId(null);
    }
  };

  const handleDelete = async (productId: number) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this product?"
    );
    if (!confirmed) return;

    setError("");
    setDeletingId(productId);
    try {
      await apiClient.delete(`/products/${productId}/`);
      await fetchProducts();
    } catch (err: any) {
      const message = err.response?.data?.detail || "Failed to delete product.";
      setError(message);
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div className="min-h-screen bg-slate-100 p-6">
      <div className="max-w-5xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold">
            {user?.role === "seller" ? "My Products" : "Products"}
          </h1>

          <div className="flex items-center gap-4">
            {!user && (
                <Link
                to="/login"
                className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 font-medium transition-colors"
                >
                Login
                </Link>
            )}

            {user?.role === "buyer" && (
                <>
                <Link to="/cart" className="text-blue-600 hover:underline">
                    Cart
                </Link>
                <Link to="/orders" className="text-blue-600 hover:underline">
                    My Orders
                </Link>
                </>
            )}
            
            {user?.role === "seller" && (
                <Link
                to="/seller/products/new"
                className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
                >
                + Add Product
                </Link>
            )}
            </div>
        </div>

        {cartMessage && (
          <p className="bg-blue-50 text-blue-700 p-3 rounded mb-4">
            {cartMessage}
          </p>
        )}

        <form
          onSubmit={handleFilterSubmit}
          className="bg-white p-4 rounded-lg shadow-sm mb-6 flex flex-wrap gap-3 items-end"
        >
          <div className="flex-1 min-w-[200px]">
            <label className="block text-sm font-medium mb-1">Search</label>
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search product name or description"
              className="w-full border border-gray-300 rounded px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Min Price</label>
            <input
              type="number"
              value={minPrice}
              onChange={(e) => setMinPrice(e.target.value)}
              className="w-28 border border-gray-300 rounded px-3 py-2"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Max Price</label>
            <input
              type="number"
              value={maxPrice}
              onChange={(e) => setMaxPrice(e.target.value)}
              className="w-28 border border-gray-300 rounded px-3 py-2"
            />
          </div>

          <button
            type="submit"
            className="bg-slate-700 text-white px-4 py-2 rounded hover:bg-slate-800"
          >
            Filter
          </button>
        </form>

        {isLoading && <p>Loading...</p>}
        {error && <p className="text-red-600">{error}</p>}

        {!isLoading && !error && products.length === 0 && (
          <p className="text-gray-500">
            {user?.role === "seller"
              ? "You haven't added any products yet."
              : "No products found"}
          </p>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
          {products.map((product) => {
            const isOwner =
              user?.role === "seller" && product.seller === user.id;

            return (
              <div
                key={product.id}
                className="bg-white rounded-lg shadow-sm p-4 flex flex-col"
              >
                {/* Action buttons stay outside the Link to avoid nested interactive elements. */}
                <Link to={`/products/${product.id}`}>
                  {product.image ? (
                    <img
                      src={product.image}
                      alt={product.product_name}
                      className="w-full h-40 object-cover rounded mb-3"
                    />
                  ) : (
                    <div className="w-full h-40 bg-gray-200 rounded mb-3 flex items-center justify-center text-gray-400">
                      No image available
                    </div>
                  )}

                  <h2 className="font-semibold text-lg hover:underline">
                    {product.product_name}
                  </h2>
                  <p className="text-sm text-gray-500 mb-2">
                    By {product.seller_username}
                  </p>
                  <p className="text-blue-600 font-bold text-xl mb-1">
                    ฿{product.price}
                  </p>
                  <p
                    className={`text-sm mb-3 ${
                      product.is_in_stock ? "text-green-600" : "text-red-600"
                    }`}
                  >
                    {product.is_in_stock
                      ? `${product.stock} item(s) in stock`
                      : "Out of stock"}
                  </p>
                </Link>

                {user?.role === "buyer" && product.is_in_stock && (
                  <button
                    onClick={() => handleAddToCart(product.id)}
                    disabled={addingId === product.id}
                    className="mt-auto bg-slate-700 text-white px-4 py-2 rounded hover:bg-slate-800 disabled:opacity-50"
                  >
                    {addingId === product.id ? "Adding..." : "Add to Cart"}
                  </button>
                )}

                {isOwner && (
                  <div className="mt-auto flex gap-2">
                    <Link
                      to={`/seller/products/${product.id}/edit`}
                      className="flex-1 text-center bg-slate-700 text-white px-3 py-2 rounded hover:bg-slate-800"
                    >
                      Edit
                    </Link>
                    <button
                      onClick={() => handleDelete(product.id)}
                      disabled={deletingId === product.id}
                      className="flex-1 bg-red-600 text-white px-3 py-2 rounded hover:bg-red-700 disabled:opacity-50"
                    >
                      {deletingId === product.id ? "Deleting..." : "Delete"}
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export default ProductListPage;