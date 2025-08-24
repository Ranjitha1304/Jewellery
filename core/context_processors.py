# core/context_processors.py
def cart_wishlist_counts(request):
    cart = request.session.get("cart", [])
    wishlist = request.session.get("wishlist_ids", [])
    return {"cart_count": len(cart), "wishlist_count": len(wishlist)}
