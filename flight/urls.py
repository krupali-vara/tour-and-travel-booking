from django.urls import path
from . import views

app_name = 'flight'

urlpatterns = [
    path('', views.flight_home, name='home'),
    path('show/', views.show, name='show'),
    path('flight/premium-options/', views.premium_option, name='premium_options'),
    path('flight/bus-options/', views.bus_option, name='bus_options'),
    path('flight/first-options/', views.first_option, name='first_options'),

    path('book_flight', views.book_flight, name='book_flight'),
    path('book_page', views.book_page, name='book_page'),
    path('first_book_page', views.first_book_page, name='first_book_page'),
    path('bus_book_page', views.bus_book_page, name='bus_book_page'),

    path('submit_travellers/', views.submit_travellers, name='submit_travellers'),

    path('success_page/', views.success_page, name='success_page'),
    path('bus_success_page/', views.bus_success_page, name='bus_success_page'),
    path('first_success_page/', views.first_success_page, name='first_success_page'),
    path('eco_success_page/', views.eco_success_page, name='eco_success_page'),

    path('create-checkout-session/', views.create_checkout_session, name='create_checkout_session'),
    path('success-payment/', views.success_payment, name='success_payment'),
]
