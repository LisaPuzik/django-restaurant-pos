from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Product, Shift, Table, Order, OrderItem
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'phone_number', 'bonuses', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Данные системы лояльности TAMBOUR', {
            'fields': ('phone_number', 'bonuses', 'birth_date')
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительные данные', {
            'fields': ('phone_number', 'bonuses', 'birth_date')
        }),
    )
@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ('number', 'uuid', 'is_free')
    readonly_fields = ('uuid',)
admin.site.register(User, CustomUserAdmin)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Shift)
admin.site.register(Order)
admin.site.register(OrderItem)