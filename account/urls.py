from django.urls import path
from account.views import *
from django.contrib.auth.views import LogoutView
from customer.views import * 
from . import views
from .views import *

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('login/', LoginView.as_view(), name='login'),
    path('register/', RegistrationView.as_view(), name='register'),
    path('activate/<str:uidb64>/<str:token>/',activate_account, name='activate'),
    path('password_reset/', CustomPasswordResetView.as_view(), name='password_reset'),
    path('password_reset_confirm/<uidb64>/<token>/', PasswordResetConfirmView.as_view(),name='password_reset_confirm'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('customer/choose-hotel/<int:hotel_id>/', views.hotel_choosing, name='hotel_choosing'),
]
