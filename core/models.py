# core/models.py
from django.db import models
from django.utils.text import slugify
from django.urls import reverse

class HeroBanner(models.Model):
    """Admin-managed hero images. Use key='rental' for the rental page banner."""
    KEY_CHOICES = (('rental', 'Rental Page'),)
    key = models.CharField(max_length=50, unique=True, choices=KEY_CHOICES)
    title = models.CharField(max_length=120, default="Collections")
    image = models.ImageField(upload_to="banners/")

    def __str__(self):
        return f"{self.get_key_display()}"

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    banner_image = models.ImageField(upload_to="category_banners/", blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return "/"
    

class Material(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Product(models.Model):
    GENDER_CHOICES = (('men', 'Men'), ('women', 'Women'))
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    material = models.ForeignKey(Material, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    short_tagline = models.CharField(max_length=120, help_text="3–4 words / short phrase")
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.5)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    main_image = models.ImageField(upload_to="products/")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            self.slug = base
            # ensure uniqueness
            counter = 1
            while Product.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{base}-{counter}"
                counter += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to="product_gallery/")

    def __str__(self):
        return f"Image of {self.product.name}"





class HomeBanner(models.Model):
    """Hero banner for home page"""
    title = models.CharField(max_length=150)
    subtitle = models.CharField(max_length=200, blank=True, null=True)
    button_text = models.CharField(max_length=50, default="Shop Now")
    button_link = models.URLField(default="/rental/")
    image = models.ImageField(upload_to="home_banners/")

    def __str__(self):
        return self.title


class HomeCategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)  # link to existing category
    display_name = models.CharField(max_length=100, blank=True, null=True)  # optional custom name
    image = models.ImageField(upload_to="home/categories/", blank=True, null=True)

    def __str__(self):
        return self.display_name or self.category.name

    def get_absolute_url(self):
        return self.category.get_absolute_url()  # assumes Category model has get_absolute_url


class HomeNewArrival(models.Model):
    """Admin-chosen products for New Arrivals grid"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="home_new_arrivals")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"New Arrival: {self.product.name}"



class SparkleDeal(models.Model):
    image = models.ImageField(upload_to='home/sparkle/', blank=True, null=True)

    def __str__(self):
        return "This Week's Sparkle Deal"

class TrendingSection(models.Model):
    image = models.ImageField(upload_to='home/trending/', blank=True, null=True)
    order = models.PositiveIntegerField(default=1)  # 1=left img, 2=right img, etc.

    def __str__(self):
        return f"Trending Section {self.order}"




class Service(models.Model):
    title = models.CharField(max_length=100)
    subtitle = models.CharField(max_length=200)
    image = models.ImageField(upload_to="services/")

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class AboutPage(models.Model):
    banner = models.ImageField(upload_to="about/", help_text="Banner image for About Us")
    customer1 = models.ImageField(upload_to="about/", help_text="Left customer image")
    customer2 = models.ImageField(upload_to="about/", help_text="Center customer image")
    customer3 = models.ImageField(upload_to="about/", help_text="Right customer image")

    def __str__(self):
        return "About Us Page"


class ContactPage(models.Model):
    banner = models.ImageField(upload_to="contact/", help_text="Banner image for Contact Us")

    def __str__(self):
        return "Contact Us Page"
