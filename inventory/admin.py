from django.contrib import admin, messages
from django.db import transaction
from django.db.models import F, Sum
from django.shortcuts import render
from django.urls import path
from django.utils.html import format_html

from .models import Product, Profile, StockAudit

class StockAuditInline(admin.TabularInline):
    model = StockAudit
    fields = ('delta', 'reason', 'performed_by', 'created_at')
    readonly_fields = fields
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'price', 'stock', 'category', 'low_stock_warning')
    list_filter = ('category',)
    search_fields = ('name', 'sku')
    list_editable = ('stock',)
    actions = ['mark_clearance']
    inlines = [StockAuditInline]

    def low_stock_warning(self, obj):
        if obj.stock < 10:
            return format_html('<span style="color: red;">Low Stock</span>')
        if 10 <= obj.stock <= 50:
            return format_html('<span style="color: orange;">Acceptable</span>')
        return format_html('<span style="color: green;">Good</span>')
    low_stock_warning.short_description = 'Stock Status'
    low_stock_warning.admin_order_field = 'stock'

    @admin.action(description='Mark selected products for clearance (50% off)')
    def mark_clearance(self, request, queryset):
        try:
            with transaction.atomic():
                for product in queryset.select_for_update():
                    original_price = product.price
                    product.price = product.price * 0.50
                    product.save()
                    StockAudit.objects.create(
                        product=product,
                        delta=0,
                        reason=f'Price marked for clearance from {original_price}.',
                        performed_by=request.user,
                    )
            self.message_user(request, f'{queryset.count()} products were successfully marked for clearance.', messages.SUCCESS)
        except Exception as exc:
            self.message_user(request, f'An error occurred: {exc}', messages.ERROR)

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('dashboard/', self.admin_site.admin_view(self.dashboard_view), name='inventory-dashboard'),
        ]
        return custom_urls + urls

    def dashboard_view(self, request):
        total_value = Product.objects.aggregate(total_value=Sum(F('price') * F('stock')))['total_value'] or 0
        low_stock_products = Product.objects.filter(stock__lt=10).order_by('stock')[:5]
        context = {
            **self.admin_site.each_context(request),
            'total_value': total_value,
            'low_stock_products': low_stock_products,
        }
        return render(request, 'admin/inventory/dashboard.html', context)

    def has_change_permission(self, request, obj=None):
        if obj is None:
            return request.user.is_active and request.user.is_staff
        if request.user.is_superuser:
            return True
        if hasattr(request.user, 'profile') and request.user.profile.managed_category:
            return obj.category == request.user.profile.managed_category
        return False


@admin.register(StockAudit)
class StockAuditAdmin(admin.ModelAdmin):
    list_display = ('product', 'delta', 'reason', 'performed_by', 'created_at')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'managed_category')
