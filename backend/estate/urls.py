
# estate/urls.py

from django.urls import path
from . import views

app_name = "estate"

urlpatterns = [
    # Property browsing
    path("", views.property_list, name="property_list"),
    path(
        "property/<int:pk>/",
        views.property_detail,
        name="property_detail"
    ),

    # Property management
    path(
        "property/create/",
        views.create_property,
        name="create_property"
    ),
    path(
        "property/<int:pk>/edit/",
        views.edit_property,
        name="edit_property"
    ),
    path(
        "property/<int:pk>/delete/",
        views.delete_property,
        name="delete_property"
    ),

    # Authentication
    path(
        "register/agent/",
        views.register_agent,
        name="register_agent"
    ),
    path(
        "register/visitor/",
        views.register_visitor,
        name="register_visitor"
    ),
    path(
        "login/",
        views.user_login,
        name="login"
    ),
    path(
        "logout/",
        views.user_logout,
        name="logout"
    ),
]
