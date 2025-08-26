from django.urls import path
from . import views

app_name = 'customer'

urlpatterns = [
    path('hotels/', views.hotel_list, name='hotel_list'),
    path('choose-hotel/<int:hotel_id>/', views.hotel_choosing, name='hotel_choosing'),
    path('room/<int:room_id>/book/', views.room_booking_detail, name='room_booking_detail'),
    path('stripe-success/', views.stripe_success, name='stripe_success'),
    path('booking-confirmation/', views.booking_confirmation, name='booking_confirmation'),
    path('booking/success/<int:booking_id>/', views.booking_success, name='booking_success'),
    path('gallery/<int:id>/', views.gallery, name='gallery'),
    path('room_gallery/<int:id>/', views.room_gallery, name='room_gallery'),

]


