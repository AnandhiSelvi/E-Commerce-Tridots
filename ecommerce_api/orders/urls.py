from django.urls import path
from .views import PlaceOrderView, OrderListView, OrderDetailView, OrderCancelView, AdminOrderUpdateView

urlpatterns = [
    path('', OrderListView.as_view(), name='order-list'),
    path('place/', PlaceOrderView.as_view(), name='place-order'),
    path('<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('<int:pk>/cancel/', OrderCancelView.as_view(), name='order-cancel'),
    path('<int:pk>/update-status/', AdminOrderUpdateView.as_view(), name='order-status-update'),
]
