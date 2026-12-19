
# estate/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import User

from .models import (
    Property,
    PropertyImage,
    AgentProfile,
    VisitorProfile,
)


def property_list(request):
    properties = Property.objects.filter(
        is_published=True,
        status="available"
    ).select_related(
        "agent",
        "country",
        "state",
        "region",
        "city",
        "local_government",
    ).prefetch_related("images")

    search = request.GET.get("search", "").strip()
    country = request.GET.get("country", "").strip()
    state = request.GET.get("state", "").strip()
    region = request.GET.get("region", "").strip()
    city = request.GET.get("city", "").strip()
    local_government = request.GET.get(
        "local_government", ""
    ).strip()

    if search:
        properties = properties.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(address__icontains=search)
        )

    if country:
        properties = properties.filter(country__name__icontains=country)

    if state:
        properties = properties.filter(state__name__icontains=state)

    if region:
        properties = properties.filter(region__name__icontains=region)

    if city:
        properties = properties.filter(city__name__icontains=city)

    if local_government:
        properties = properties.filter(
            local_government__name__icontains=local_government
        )

    return render(request, "estate/property_list.html", {
        "properties": properties,
        "anonymous_visitor": not request.user.is_authenticated,
    })


def property_detail(request, pk):
    property_obj = get_object_or_404(
        Property.objects.select_related(
            "agent",
            "country",
            "state",
            "region",
            "city",
            "local_government",
        ).prefetch_related("images"),
        pk=pk,
        is_published=True,
    )

    agent = get_object_or_404(
        AgentProfile,
        user=property_obj.agent
    )

    return render(request, "estate/property_detail.html", {
        "property": property_obj,
        "agent": agent,
        "anonymous_visitor": not request.user.is_authenticated,
        "copy_address": property_obj.full_address,
    })


def register_agent(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        full_name = request.POST.get("full_name", "").strip()
        phone = request.POST.get("phone_number", "").strip()
        address = request.POST.get("address", "").strip()

        if not all([username, email, password, full_name, phone, address]):
            messages.error(request, "All fields are required.")
            return redirect("estate:register_agent")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("estate:register_agent")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("estate:register_agent")

        if len(password) < 8:
            messages.error(request, "Password must contain at least 8 characters.")
            return redirect("estate:register_agent")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        AgentProfile.objects.create(
            user=user,
            full_name=full_name,
            phone_number=phone,
            address=address,
        )

        login(request, user)
        messages.success(request, "Agent account created successfully.")
        return redirect("estate:property_list")

    return render(request, "estate/register_agent.html")


def register_visitor(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        full_name = request.POST.get("full_name", "").strip()

        if not all([username, email, password, full_name]):
            messages.error(request, "All fields are required.")
            return redirect("estate:register_visitor")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("estate:register_visitor")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("estate:register_visitor")

        if len(password) < 8:
            messages.error(request, "Password must contain at least 8 characters.")
            return redirect("estate:register_visitor")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        VisitorProfile.objects.create(
            user=user,
            full_name=full_name,
            phone_number=request.POST.get("phone_number", "").strip(),
        )

        login(request, user)
        messages.success(request, "Visitor account created successfully.")
        return redirect("estate:property_list")

    return render(request, "estate/register_visitor.html")


def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is not None:
            login(request, user)
            return redirect("estate:property_list")

        messages.error(request, "Invalid username or password.")

    return render(request, "estate/login.html")


def user_logout(request):
    logout(request)
    return redirect("estate:property_list")


@login_required
def create_property(request):
    if not AgentProfile.objects.filter(user=request.user).exists():
        raise PermissionDenied("Only registered agents can create properties.")

    if request.method == "POST":
        property_obj = Property(
            agent=request.user,
            title=request.POST.get("title", "").strip(),
            description=request.POST.get("description", "").strip(),
            price=request.POST.get("price"),
            currency=request.POST.get("currency", "NGN").upper(),
            property_type=request.POST.get("property_type"),
            listing_type=request.POST.get("listing_type"),
            country_id=request.POST.get("country"),
            state_id=request.POST.get("state"),
            region_id=request.POST.get("region") or None,
            city_id=request.POST.get("city"),
            local_government_id=request.POST.get(
                "local_government"
            ) or None,
            address=request.POST.get("address", "").strip(),
            bedrooms=request.POST.get("bedrooms", 0),
            bathrooms=request.POST.get("bathrooms", 0),
            area=request.POST.get("area") or None,
            area_unit=request.POST.get("area_unit", "sqm"),
        )

        try:
            property_obj.full_clean()
            property_obj.save()

            for image in request.FILES.getlist("images"):
                PropertyImage.objects.create(
                    property=property_obj,
                    image=image,
                )

            messages.success(
                request,
                "Property created successfully. Awaiting publication."
            )

            return redirect("estate:property_list")

        except Exception as error:
            messages.error(request, str(error))

    return render(request, "estate/create_property.html")


@login_required
def edit_property(request, pk):
    property_obj = get_object_or_404(Property, pk=pk)

    if property_obj.agent_id != request.user.id:
        raise PermissionDenied("You cannot edit another agent's property.")

    if request.method == "POST":
        property_obj.title = request.POST.get("title", "").strip()
        property_obj.description = request.POST.get(
            "description", ""
        ).strip()
        property_obj.price = request.POST.get("price")
        property_obj.address = request.POST.get("address", "").strip()

        try:
            property_obj.full_clean()
            property_obj.save()

            for image in request.FILES.getlist("images"):
                PropertyImage.objects.create(
                    property=property_obj,
                    image=image,
                )

            messages.success(request, "Property updated successfully.")
            return redirect("estate:property_detail", pk=pk)

        except Exception as error:
            messages.error(request, str(error))

    return render(request, "estate/edit_property.html", {
        "property": property_obj,
    })


@login_required
@require_POST
def delete_property(request, pk):
    property_obj = get_object_or_404(Property, pk=pk)

    if property_obj.agent_id != request.user.id:
        raise PermissionDenied("You cannot delete another agent's property.")

    property_obj.delete()

    messages.success(request, "Property deleted successfully.")
    return redirect("estate:property_list")
