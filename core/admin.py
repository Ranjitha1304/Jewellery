# core/admin.py
from django.contrib import admin
from .models import Category, Material, Product, ProductImage, HeroBanner
from .models import Service


@admin.register(HeroBanner)
class HeroBannerAdmin(admin.ModelAdmin):
    list_display = ("key", "title")

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "material", "price_per_day", "rating", "gender", "is_active")
    list_filter = ("category", "material", "gender", "is_active")
    search_fields = ("name", "short_tagline")
    inlines = [ProductImageInline]




from .models import HomeBanner, HomeCategory, HomeNewArrival

@admin.register(HomeBanner)
class HomeBannerAdmin(admin.ModelAdmin):
    list_display = ("title", "button_text", "button_link")
    search_fields = ("title",)

@admin.register(HomeCategory)
class HomeCategoryAdmin(admin.ModelAdmin):
    list_display = ("category", "display_name")


@admin.register(HomeNewArrival)
class HomeNewArrivalAdmin(admin.ModelAdmin):
    list_display = ("product", "order")
    list_editable = ("order",)
    ordering = ("order",)



from django.utils.html import format_html

from .models import SparkleDeal, TrendingSection


@admin.register(SparkleDeal)
class SparkleDealAdmin(admin.ModelAdmin):
    """
    One record is enough. Admin uploads only the left-side image
    for the yellow 'This Week’s Sparkle Deal' banner.
    """
    list_display = ("id", "image_preview")
    readonly_fields = ("image_preview",)
    fieldsets = (
        (None, {"fields": ("image", "image_preview")}),
    )

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:90px;border-radius:8px;" />', obj.image.url)
        return "—"
    image_preview.short_description = "Preview"


@admin.register(TrendingSection)
class TrendingSectionAdmin(admin.ModelAdmin):
    """
    Upload images for the three 'Trending Now' blocks.
    Set order = 1 (image left), 2 (image right), 3 (image left).
    """
    list_display = ("image_preview","order")
    list_editable = ("order",)
    ordering = ("order",)
    readonly_fields = ("image_preview",)
    fieldsets = (
        (None, {"fields": ("order", "image", "image_preview")}),
    )

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:90px;border-radius:8px;" />', obj.image.url)
        return "—"
    image_preview.short_description = "Preview"



@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "subtitle", "order", "image_preview")
    list_editable = ("order",)
    ordering = ("order",)
    readonly_fields = ("image_preview",)

    def image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" width="100" height="60" />'
        return "-"
    image_preview.allow_tags = True
    image_preview.short_description = "Preview"


from .models import AboutPage, ContactPage

@admin.register(AboutPage)
class AboutPageAdmin(admin.ModelAdmin):
    list_display = ("id",)

@admin.register(ContactPage)
class ContactPageAdmin(admin.ModelAdmin):
    list_display = ("id",)
