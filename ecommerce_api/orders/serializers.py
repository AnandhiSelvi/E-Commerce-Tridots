from rest_framework import serializers
from django.db import transaction
from .models import Order, OrderItem
from cart.models import Cart

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ('id', 'product', 'product_name', 'product_price', 'quantity', 'subtotal')

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'user_email', 'status', 'status_display', 'payment_method',
                  'payment_status', 'shipping_address', 'total_amount', 'notes',
                  'items', 'created_at', 'updated_at')
        read_only_fields = ('id', 'user_email', 'total_amount', 'status', 'created_at', 'updated_at')

class PlaceOrderSerializer(serializers.Serializer):
    shipping_address = serializers.CharField()
    payment_method = serializers.ChoiceField(choices=['COD', 'ONLINE', 'UPI'])
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        user = self.context['request'].user
        try:
            cart = Cart.objects.prefetch_related('items__product').get(user=user)
        except Cart.DoesNotExist:
            raise serializers.ValidationError('Cart not found.')
        if not cart.items.exists():
            raise serializers.ValidationError('Your cart is empty.')
        # Validate stock for all items
        for item in cart.items.all():
            if item.quantity > item.product.stock:
                raise serializers.ValidationError(
                    f'Insufficient stock for {item.product.name}. Available: {item.product.stock}')
        attrs['cart'] = cart
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        user = self.context['request'].user
        cart = validated_data.pop('cart')
        total = cart.total

        order = Order.objects.create(
            user=user,
            total_amount=total,
            **validated_data
        )

        for item in cart.items.select_related('product').all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_name=item.product.name,
                product_price=item.product.effective_price,
                quantity=item.quantity,
                subtotal=item.subtotal
            )
            # Deduct stock
            item.product.stock -= item.quantity
            item.product.save(update_fields=['stock'])

        cart.items.all().delete()
        return order

class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ('status', 'payment_status')
