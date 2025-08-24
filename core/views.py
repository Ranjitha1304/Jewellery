# core/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Product, Category, Material, HeroBanner, HomeBanner, HomeCategory, HomeNewArrival
from .models import SparkleDeal, TrendingSection, Service



def home(request):
    # Banner: take the first HomeBanner (only the image is used on the right)
    home_banner = HomeBanner.objects.first()

    # Shop by Category: manual cards controlled in Admin
    home_categories = HomeCategory.objects.all()[:5]

    # New Arrivals: admin-picked products
    arrivals_rel = HomeNewArrival.objects.select_related("product").order_by("order")[:9]
    new_arrivals = [rel.product for rel in arrivals_rel if rel.product and rel.product.is_active]

    # Wishlist ids for heart state
    wishlist_ids = request.session.get("wishlist_ids", [])

    sparkle = SparkleDeal.objects.first()   # Only 1 image
    trending_sections = TrendingSection.objects.order_by('order')[:3]  # 3 sections

    services = Service.objects.all()

    context = {
        "home_banner": home_banner,
        "home_categories": home_categories,
        "new_arrivals": new_arrivals,
        "wishlist_ids": wishlist_ids,
        "sparkle": sparkle,
        "trending_sections": trending_sections,
        "services": services,
    }
    return render(request, "home.html", context)




# --- Wishlist helpers (session-based) ---
def _get_wishlist_ids(request):
    return set(request.session.get("wishlist_ids", []))

def _save_wishlist_ids(request, ids_set):
    request.session["wishlist_ids"] = list(ids_set)
    request.session.modified = True

def wishlist_toggle(request, product_id):
    ids = _get_wishlist_ids(request)
    if product_id in ids:
        ids.remove(product_id)
    else:
        ids.add(product_id)
    _save_wishlist_ids(request, ids)
    # redirect back
    return redirect(request.META.get("HTTP_REFERER", "rental"))

def wishlist_page(request):
    ids = _get_wishlist_ids(request)
    products = Product.objects.filter(pk__in=ids, is_active=True)
    paginator = Paginator(products.order_by("-created_at"), 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "wishlist.html", {"page_obj": page_obj})

# --- Filtering utilities ---
def _apply_filters(queryset, request):
    category = request.GET.get("category")  # slug
    material = request.GET.get("material")  # slug
    price = request.GET.get("price")        # under|medium|over
    gender = request.GET.get("gender")      # men|women

    if category:
        queryset = queryset.filter(category__slug=category)
    if material:
        queryset = queryset.filter(material__slug=material)
    if gender in ("men", "women"):
        queryset = queryset.filter(gender=gender)

    if price == "under":
        queryset = queryset.filter(price_per_day__lt=2000)
    elif price == "medium":
        queryset = queryset.filter(price_per_day__lte=4000)
    elif price == "over":
        queryset = queryset.filter(price_per_day__gt=6000)

    return queryset

def rental_list(request):
    # Fetch banner for rental page
    # Default banner (HeroBanner)
    default_banner = HeroBanner.objects.filter(key="rental").first()
    banner_url = default_banner.image.url if default_banner else ""
    banner_title = default_banner.title if default_banner else "Collections"

    is_category_page = False
    active_category = None

    # Base queryset
    products = Product.objects.filter(is_active=True).select_related("category", "material")

    # Apply custom filters (if you have a helper function)
    products = _apply_filters(products, request)

    # If category filter applied → override banner
    category_slug = request.GET.get("category")
    if category_slug:
        category = Category.objects.filter(slug=category_slug).first()
        if category and category.banner_image:
            banner_url = category.banner_image.url   # ✅ correct field
            banner_title = category.name             # ✅ use category name as title
        is_category_page = True
        active_category = category

    # Paginate - 9 per page (3x3 grid)
    paginator = Paginator(products.order_by("created_at"), 9)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # ✅ Fetch wishlist IDs from session (default empty list)
    wishlist_ids = request.session.get("wishlist_ids", [])

    context = {
        "banner_url": banner_url,
        "banner_title": banner_title,
        "categories": Category.objects.all().order_by("id"),
        "materials": Material.objects.all().order_by("id"),
        "page_obj": page_obj,
        "wishlist_ids": wishlist_ids,   # available in template
        "active": {
            "category": request.GET.get("category", ""),
            "material": request.GET.get("material", ""),
            "price": request.GET.get("price", ""),
            "gender": request.GET.get("gender", ""),
        },
        "is_category_page": is_category_page,
        "active_category": active_category,
    }
    return render(request, "rental.html", context)

def category_list(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(is_active=True, category=category).select_related("material")
    products = _apply_filters(products, request)  # still respect material/price/gender if given

    # 12 per page, 4 per row (flex)
    paginator = Paginator(products.order_by("created_at"), 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "category": category,
        "page_obj": page_obj,
        "is_category_page": True,
    }
    return render(request, "category_list.html", context)


def rental(request):
    # later: query DB for items
    return render(request, "rental.html")


# def cart(request):
#     return render(request, "cart.html")

def wishlist(request):
    return render(request, "wishlist.html")

def search(request):
    q = request.GET.get("q", "").strip()
    # later: perform search in DB
    return render(request, "search.html", {"query": q})



from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.urls import reverse
from django.db.models import Q
from decimal import Decimal, ROUND_HALF_UP
from .models import Product, Category, Material, HeroBanner

# ---------- helpers ----------

JEWELRY_COLORS = ["Yellow Gold", "Rose Gold", "Copper", "Brass", "White Gold"]

def mm_from_ring_size(size_num: int|float):
    # Placeholder conversion so labels look like your screenshot
    # Example: 12 -> ~56.4mm; tweak as you prefer
    try:
        mm = Decimal(size_num) * Decimal("4.7")
        return f"{mm.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)}mm"
    except Exception:
        return ""

def _cart(request) -> dict:
    return request.session.get("cart", {})

def _save_cart(request, cart: dict):
    request.session["cart"] = cart
    request.session.modified = True



# ---------- product detail ----------

def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category", "material"),
        slug=slug, is_active=True
    )

    # ---------- gallery setup ----------
    thumbs = []

    # main image first
    if product.main_image:
        thumbs.append(product.main_image.url)

    # If you have a related ProductImage model (FK -> Product)
    # otherwise comment this out
    if hasattr(product, "images"):
        thumbs += [img.image.url for img in product.images.all()[:4]]

    # ensure unique, keep max 5 images total
    thumbs = list(dict.fromkeys(thumbs))[:5]

    # fallback placeholder if no images at all
    if not thumbs:
        thumbs = ["/static/img/placeholder.png"]   # placeholder path

    small_thumbs = thumbs[1:4]   # left side (3 thumbnails)
    big_image = thumbs[0]        # main image
    extra_images = thumbs        # pass all in case you need them

    # ---------- defaults ----------
    default_size = 12
    default_color = JEWELRY_COLORS[0]

    context = {
        "product": product,
        "small_thumbs": small_thumbs,
        "big_image": big_image,
        "extra_images": extra_images,   # placeholder if needed
        "colors": JEWELRY_COLORS,
        "default_size": default_size,
        "default_mm": mm_from_ring_size(default_size),
        "default_color": default_color,
    }
    return render(request, "product_detail.html", context)

# ---------- cart (session-based) ----------

def add_to_cart(request, product_id):
    if request.method != "POST":
        return redirect("cart")

    product = get_object_or_404(Product, pk=product_id, is_active=True)

    size = request.POST.get("size", "12")
    color = request.POST.get("color", JEWELRY_COLORS[0])
    qty = max(1, min(5, int(request.POST.get("qty", "1"))))

    cart = _cart(request)

    key = f"{product_id}:{size}:{color}"
    if key in cart:
        cart[key]["qty"] = max(1, min(5, cart[key]["qty"] + qty))
    else:
        cart[key] = {
            "product_id": product.id,
            "slug": product.slug,
            "name": product.name,
            "image": product.main_image.url if product.main_image else "",
            "price": float(product.price_per_day),
            "size": size,
            "color": color,
            "material": product.material.name if product.material else "",
            "qty": qty,
        }

    _save_cart(request, cart)
    return redirect("cart")

def cart_view(request):
    cart = _cart(request)
    items = []
    subtotal = Decimal("0.00")
    for key, line in cart.items():
        line_total = Decimal(str(line["price"])) * Decimal(line["qty"])
        subtotal += line_total
        items.append({
            **line,
            "line_total": float(line_total),
        })
    context = {"items": items, "subtotal": float(subtotal), "total": float(subtotal)}
    return render(request, "cart.html", context)

def update_cart(request, product_id):
    if request.method != "POST":
        return redirect("cart")
    size = request.POST.get("size")
    color = request.POST.get("color")
    qty = max(1, min(5, int(request.POST.get("qty", "1"))))
    key = f"{product_id}:{size}:{color}"

    cart = _cart(request)
    if key in cart:
        cart[key]["qty"] = qty
        _save_cart(request, cart)
    return redirect("cart")

def remove_from_cart(request, product_id):
    if request.method != "POST":
        return redirect("cart")
    size = request.POST.get("size")
    color = request.POST.get("color")
    key = f"{product_id}:{size}:{color}"

    cart = _cart(request)
    if key in cart:
        del cart[key]
        _save_cart(request, cart)
    return redirect("cart")

def clear_cart(request):
    if request.method == "POST":
        _save_cart(request, {})
    return redirect("cart")


from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from .models import AboutPage, ContactPage
from django.conf import settings

def about_us(request):
    about = AboutPage.objects.first()
    return render(request, "about_us.html", {"about": about})

def contact_us(request):
    contact = ContactPage.objects.first()
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        found = request.POST.get("found")

        # Validations
        if not name.isalpha() or len(name) < 3 or len(name) > 20:
            messages.error(request, "Name should be 3-20 letters only.")
            return redirect("contact_us")

        import re
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            messages.error(request, "Enter a valid email.")
            return redirect("contact_us")

        if not phone.isdigit() or len(phone) != 10:
            messages.error(request, "Phone number must be exactly 10 digits.")
            return redirect("contact_us")

        # Send mail
        send_mail(
            subject="New Contact Request",
            message=f"Name: {name}\nEmail: {email}\nPhone: {phone}\nFound us via: {found}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.DEFAULT_FROM_EMAIL],
        )

        messages.success(request, "Thanks for reaching out! We will contact you soon.")
        return redirect("contact_us")

    return render(request, "contact_us.html", {"contact": contact})


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.contrib import messages
import re

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Invalid credentials")
    return render(request, "login.html")

def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if not re.match(r"^[A-Za-z0-9_]{3,20}$", username):
            messages.error(request, "Username must be 3-20 chars (letters, numbers, underscore)")
            return redirect("signup")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("signup")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("signup")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect("signup")

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        messages.success(request, "Account created successfully. Please log in.")
        return redirect("login")

    return render(request, "signup.html")



from django.contrib import messages

def proceed_payment(request):
    if request.method == "POST":
        # clear cart if you want
        request.session['cart'] = {}
        messages.success(request, "Thank you for shopping with us!")
        return redirect('cart')  
    return redirect('cart')
