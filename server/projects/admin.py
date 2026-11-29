from django.contrib import admin
from .models import Organization, Project

# Register your models here.

class ProjectInLine(admin.TabularInline):
    model = Project
    extra = 0
    fields = ('name', 'slug', 'platform', 'is_active')
    show_change_link = True
    
@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'created_at')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    filter_horizontal = ('members',)
    inlines = [ProjectInLine]
    
@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'organization', 'platform', 'is_active', 'created_at')
    list_filter = ("platform", "is_active", "organization")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("public_key", "created_at")