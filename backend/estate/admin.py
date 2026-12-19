
# estate/admin.py

from django.contrib import admin
from .models import (
    Country,
    State,
    Region,
    City,
    LocalGovernment,
    AgentProfile,
    VisitorProfile,
    Property,
    PropertyImage,
)


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ("name", "country")
    list_filter = ("country",)
    search_fields = ("name",)


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("name", "state")
    list_filter = ("state",)
    search_fields = ("name",)


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("name", "region")
    list_filter = ("region",)
    search_fields = ("name",)


@admin.register(LocalGovernment)
class LocalGovernmentAdmin(admin.ModelAdmin):
    list_display = ("name", "city")
    list_filter = ("city",)
    search_fields = ("name",)


@admin.register(AgentProfile)
class AgentProfileAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "phone_number",
        "user",
        "is_verified",
        "created_at",
    )
    list_filter = ("is_verified",)
    search_fields = ("full_name", "phone_number", "user__email")


@admin.register(VisitorProfile)
class VisitorProfileAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "phone_number",
        "user",
        "created_at",
    )
    search_fields = ("full_name", "user__email")


class PropertyImageInline(admin.TabularInline):
    model = PropertyImage
    extra = 1


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "agent",
        "property_type",
        "listing_type",
        "price",
        "country",
        "city",
        "status",
        "is_published",
        "created_at",
    )

    list_filter = (
        "country",
        "state",
        "city",
        "property_type",
        "listing_type",
        "status",
        "is_published",
    )

    search_fields = (
        "title",
        "description",
        "address",
        "agent__username",
        "agent__email",
    )

    readonly_fields = ("created_at", "updated_at")

    inlines = [PropertyImageInline]

    list_per_page = 30


@admin.register(PropertyImage)
class PropertyImageAdmin(admin.ModelAdmin):
    list_display = (
        "property",
        "caption",
        "is_featured",
        "uploaded_at",
    )
    list_filter = ("is_featured",)
    search_fields = ("property__title", "caption")
