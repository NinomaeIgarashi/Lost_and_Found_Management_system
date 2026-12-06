from django.urls import path

from . import api_views, views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('items/', views.item_list, name='item_list'),
    path('items/create/', views.item_create, name='item_create'),
    path('items/<int:pk>/', views.item_detail, name='item_detail'),
    path('items/<int:pk>/edit/', views.item_update, name='item_update'),
    path('items/<int:pk>/delete/', views.item_delete, name='item_delete'),
    path('claims/<int:pk>/status/', views.claim_update_status, name='claim_update_status'),
    path('api/items/', api_views.api_items, name='api_items'),
    path('api/items/<int:pk>/', api_views.api_item_detail, name='api_item_detail'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
]
