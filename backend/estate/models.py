
# estate/models.py

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, RegexValidator
from django.core.exceptions import ValidationError


class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=3, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Countries"

    def __str__(self):
        return self.name


class State(models.Model):
    country = models.ForeignKey(
        Country, on_delete=models.CASCADE,
        related_name="states"
    )
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ("country", "name")
        ordering = ["name"]

    def __str__(self):
        return f"{self.name}, {self.country.name}"


class Region(models.Model):
    state = models.ForeignKey(
        State, on_delete=models.CASCADE,
        related_name="regions"
    )
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ("state", "name")
        ordering = ["name"]

    def __str__(self):
        return self.name



class City(models.Model):
    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT,
        related_name="cities",
        blank=True,
        null=True
    )

    # Direct state relationship supports cities without regions.
    state = models.ForeignKey(
        State,
        on_delete=models.PROTECT,
        related_name="cities"
    )

    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ("state", "region", "name")
        ordering = ["name"]

    def clean(self):
        super().clean()

        if self.region_id and self.state_id:
            if self.region.state_id != self.state_id:
                raise ValidationError(
                    "The selected region does not belong to this state."
                )

    def __str__(self):
        return self.name



class LocalGovernment(models.Model):
    city = models.ForeignKey(
        City, on_delete=models.CASCADE,
        related_name="local_governments"
    )
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ("city", "name")
        ordering = ["name"]

    def __str__(self):
        return self.name


class AgentProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="agent_profile"
    )
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=25)
    address = models.TextField()
    profile_picture = models.ImageField(
        upload_to="agents/",
        blank=True,
        null=True
    )
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class VisitorProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="visitor_profile"
    )
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(
        max_length=25,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class Property(models.Model):

    PROPERTY_TYPES = [
        ("house", "House"),
        ("apartment", "Apartment"),
        ("land", "Land"),
        ("commercial", "Commercial"),
        ("office", "Office"),
        ("warehouse", "Warehouse"),
    ]

    LISTING_TYPES = [
        ("sale", "For Sale"),
        ("rent", "For Rent"),
        ("shortlet", "Shortlet"),
    ]

    STATUS_CHOICES = [
        ("available", "Available"),
        ("sold", "Sold"),
        ("rented", "Rented"),
    ]

    agent = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="properties"
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    price = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    currency = models.CharField(
        max_length=3,
        default="NGN"
    )

    property_type = models.CharField(
        max_length=20,
        choices=PROPERTY_TYPES
    )

    listing_type = models.CharField(
        max_length=20,
        choices=LISTING_TYPES
    )

    country = models.ForeignKey(
        Country, on_delete=models.PROTECT,
        related_name="properties"
    )

    state = models.ForeignKey(
        State, on_delete=models.PROTECT,
        related_name="properties"
    )

    region = models.ForeignKey(
    Region,
    on_delete=models.PROTECT,
    related_name="properties",
    blank=True,
    null=True
    )

    city = models.ForeignKey(
        City, on_delete=models.PROTECT,
        related_name="properties"
    )

    local_government = models.ForeignKey(
        LocalGovernment, on_delete=models.PROTECT,
        related_name="properties",
        blank=True, null=True
    )

    address = models.TextField()
    bedrooms = models.PositiveSmallIntegerField(default=0)
    bathrooms = models.PositiveSmallIntegerField(default=0)
    area = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )
    area_unit = models.CharField(
        max_length=20,
        default="sqm"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="available"
    )

    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["country", "state"]),
            models.Index(fields=["city", "status"]),
            models.Index(fields=["is_published", "created_at"]),
        ]

    
        def clean(self):
            super().clean()

            # Validate state and country
            if self.state_id and self.country_id:
                if self.state.country_id != self.country_id:
                    raise ValidationError({
                        "state": "State must belong to the selected country."
                    })

            # Validate region and state
            if self.region_id and self.state_id:
                if self.region.state_id != self.state_id:
                    raise ValidationError({
                        "region": "Region must belong to the selected state."
                    })

            # Validate city and state
            if self.city_id and self.state_id:
                if self.city.state_id != self.state_id:
                    raise ValidationError({
                        "city": "City must belong to the selected state."
                    })

            # Validate city and region
            if self.city_id and self.region_id:
                if self.city.region_id != self.region_id:
                    raise ValidationError({
                        "city": "City must belong to the selected region."
                    })

            # Validate local government and city
            if self.local_government_id and self.city_id:
                if self.local_government.city_id != self.city_id:
                    raise ValidationError({
                        "local_government": (
                            "Local government must belong to the selected city."
                        )
                    })


    @property
    def full_address(self):
        parts = [
            self.address,
            self.local_government.name if self.local_government else None,
            self.city.name if self.city else None,
            self.region.name if self.region else None,
            self.state.name if self.state else None,
            self.country.name if self.country else None,
        ]
        return ", ".join(part for part in parts if part)


def validate_property_image(image):
    max_size = 5 * 1024 * 1024

    if image.size > max_size:
        raise ValidationError("Image size must not exceed 5MB.")

    allowed_types = ["image/jpeg", "image/png", "image/webp"]

    if getattr(image, "content_type", None) not in allowed_types:
        raise ValidationError(
            "Only JPEG, PNG and WebP images are allowed."
        )


class PropertyImage(models.Model):
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image = models.ImageField(
        upload_to="properties/",
        validators=[validate_property_image]
    )

    caption = models.CharField(max_length=200, blank=True)
    is_featured = models.BooleanField(default=False)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "uploaded_at"]

    def __str__(self):
        return f"Image for {self.property.title}"
