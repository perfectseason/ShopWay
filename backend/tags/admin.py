from django.contrib import admin

from .models import tag


@admin.register(tag)
class tagAdmin(admin.ModelAdmin):
    search_fields = ['label']


