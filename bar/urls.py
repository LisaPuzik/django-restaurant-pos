from django.contrib.auth.views import LogoutView, PasswordChangeView
from django.urls import path, reverse_lazy
from . import views

urlpatterns = [
    path('', views.welcome_view, name='welcome'),
    path('table/<uuid:table_uuid>/', views.table_entry_view, name='table_entry'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('activate/<uidb64>/<token>/', views.activate_account_view, name='activate'),
    path('menu/', views.menu_view, name='menu'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/update/<int:item_id>/<str:action>/', views.update_cart_item_view, name='update_cart_item'),
    path('cart/send-to-bar/', views.send_to_bar_view, name='send_to_bar'),
    path('cart/request-bill/', views.request_bill_view, name='request_bill'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/review/<int:order_id>/', views.submit_review_view, name='submit_review'),
    path('logout/', LogoutView.as_view(next_page='welcome'), name='logout'),
    path('profile/password/', PasswordChangeView.as_view(template_name='auth/change_password.html', success_url=reverse_lazy('profile')), name='password_change'),
    path('staff/login/', views.staff_login_view, name='staff_login'),
    path('staff/', views.staff_dashboard_view, name='staff_dashboard'),
    path('staff/shift/start/', views.start_shift_view, name='start_shift'),
    path('staff/shift/close/', views.close_shift_view, name='close_shift'),
    path('staff/item/<int:item_id>/status/<str:new_status>/', views.update_item_status_view, name='update_item_status'),
    path('staff/order/<int:order_id>/close/', views.close_order_view, name='close_order'),
    path('staff/logout/', LogoutView.as_view(next_page='staff_login'), name='staff_logout'),
]