from django.contrib import admin

from .models import Category, ClaimRequest, LostFoundItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(LostFoundItem)
class LostFoundItemAdmin(admin.ModelAdmin):
    list_display = (
        'tracking_code',
        'title',
        'category',
        'report_type',
        'status',
        'location',
        'date_reported',
        'reported_by',
    )
    list_filter = ('report_type', 'status', 'category', 'date_reported')
    search_fields = ('tracking_code', 'title', 'location', 'description')
    readonly_fields = ('tracking_code', 'created_at', 'updated_at')


@admin.register(ClaimRequest)
class ClaimRequestAdmin(admin.ModelAdmin):
    list_display = ('claim_code', 'item', 'claimant', 'status', 'submitted_at')
    list_filter = ('status', 'submitted_at')
    search_fields = ('claim_code', 'item__tracking_code', 'item__title', 'claimant__username')
    readonly_fields = ('claim_code', 'submitted_at')
