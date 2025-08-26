from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.views import PasswordChangeView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import logout
from django.contrib import messages
from django.urls import reverse_lazy
from .forms import BookingForm
from .models import *
from datetime import time
from django.contrib.auth.decorators import login_required
from datetime import datetime
from django.db.models import Q, Avg, Count, Min
from django.views.decorators.http import require_http_methods
from .models import HotelDetails
from .forms import BookingForm
from django.db.models.functions import Lower
from functools import reduce
import stripe
from django.conf import settings
from decimal import Decimal
from django.views.decorators.csrf import csrf_exempt
from django.urls import reverse
from stripe import api_key, checkout
import stripe
from datetime import datetime

class CustomerPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'customer/password_change.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        response = super().form_valid(form)
        logout(self.request)
        messages.success(self.request, "Password changed successfully. Please log in with your new password.")
        return response

    def form_invalid(self, form):
        messages.error(self.request, "There was an error changing your password. Please try again.")
        return super().form_invalid(form)

@require_http_methods(["GET", "POST"])
def hotel_list(request):
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            request.session['booking'] = {
                'check_in': str(form.cleaned_data['check_in']),
                'check_out': str(form.cleaned_data['check_out']),
                'guests': form.cleaned_data['guests'],
                'location': form.cleaned_data['location'].lower(),
            }
            return redirect('customer:hotel_list')
    else:
        form = BookingForm(initial=request.session.get('booking', {}))

    hotels = HotelDetails.objects.annotate(
        avg_rating=Avg('reviews__rating'),
        min_price=Min('rooms__price'),
    ).prefetch_related('hotelphotos')

    session_city = request.session.get('booking', {}).get('location', '')
    print("📍 Session City:", session_city)

    if session_city:
        hotels = hotels.annotate(city_lower=Lower('city')).filter(city_lower=session_city.lower())

    area_selected = request.GET.getlist('area')
    print("🏘️ Selected areas:", area_selected)

    if area_selected:
        area_selected = [a.lower() for a in area_selected]
        hotels = hotels.annotate(area_lower=Lower('area')).filter(area_lower__in=area_selected)

    price_ranges = request.GET.getlist('price')
    price_filters = []
    for price in price_ranges:
        if price == "lt1000":
            price_filters.append(Q(min_price__lt=1000))
        elif price == "1000to2000":
            price_filters.append(Q(min_price__gte=1000, min_price__lte=2000))
        elif price == "gt2000":
            price_filters.append(Q(min_price__gt=2000))
    if price_filters:
        hotels = hotels.filter(reduce(lambda x, y: x | y, price_filters))

    rating_ranges = request.GET.getlist('rating')
    rating_filters = []
    for rating in rating_ranges:
        if rating == "4plus":
            rating_filters.append(Q(avg_rating__gte=4))
        elif rating == "3to4":
            rating_filters.append(Q(avg_rating__gte=3, avg_rating__lt=4))
        elif rating == "below3":
            rating_filters.append(Q(avg_rating__lt=3))
    if rating_filters:
        hotels = hotels.filter(reduce(lambda x, y: x | y, rating_filters))

    areas = HotelDetails.objects.filter(city__iexact=session_city).annotate(
        area_lower=Lower('area')
    ).values_list('area_lower', flat=True).distinct()

    print("🏙️ Areas available:", list(areas))
    print("🏨 Final hotel count:", hotels.count())

    return render(request, 'customer/hotel.html', {
        'form': form,
        'hotels': hotels,
        'areas': areas,
        'area_selected': area_selected,
        'price_ranges': price_ranges,
        'rating_ranges': rating_ranges,
    })

def hotel_choosing(request, hotel_id=None):
    hotelinfo = get_object_or_404(HotelDetails, id=hotel_id)
    facilities = HotelFacility.objects.filter(hotel=hotelinfo).first()
    rooms = RoomDetails.objects.filter(hotel=hotelinfo)
    policies = Policy.objects.filter(hotel=hotelinfo).first()
    reviews = Review.objects.filter(hotel=hotelinfo)

    review_count = reviews.count()
    average_rating = reviews.aggregate(avg=Avg('rating'))['avg'] or 0

    session_booking = request.session.get('booking')
    booking_data = None
    guests = int(session_booking.get('guests', 1))
    if session_booking:
        try:
            check_in = datetime.strptime(session_booking.get('check_in'), "%Y-%m-%d").date()
            check_out = datetime.strptime(session_booking.get('check_out'), "%Y-%m-%d").date()
        except Exception:
            check_in = check_out = None

        booking_data = {
            'check_in': check_in,
            'check_out': check_out,
            'adults': session_booking.get('guests', 1),
            'total_price': None,
        }
        if check_in and check_out and rooms.exists():
            nights = (check_out - check_in).days
            room_price = rooms.first().price
            total_price = nights * room_price
            booking_data['total_price'] = total_price

    tax_percent = 10  # 10%

    context = {
        'hotelinfo': hotelinfo,
        'facilities': facilities,
        'rooms': rooms,
        'policies': policies,
        'reviews': reviews,
        'booking': booking_data,
        'review_count':review_count,
        'average_rating': round(average_rating, 1),
        'guests':guests,
        'tax_percent':tax_percent,
        'nights':nights,

    }
    return render(request, 'customer/hotel_choosing.html', context)

@login_required
def room_booking_detail(request, room_id):
    room = get_object_or_404(RoomDetails, id=room_id)

    hotel = room.hotel
    booking_data = request.session.get('booking', {})
    policy = Policy.objects.filter(hotel=hotel).first()

    total_price = float(request.GET.get('total_price'))
    rooms = int(request.GET.get('rooms', 1))
    nights = int(request.GET.get('nights', 1))
    roomprice = float(request.GET.get('room_price'))
    tax_amount = request.GET.get('tax_amount')


    try:
        check_in = datetime.strptime(booking_data.get('check_in'), '%Y-%m-%d').date()
        check_out = datetime.strptime(booking_data.get('check_out'), '%Y-%m-%d').date()
        guests = int(booking_data.get('guests', 1))
    except Exception:
        return render(request, 'customer/error.html', {'message': 'Invalid session data. Please re-book.'})

    room_price = room.price
    total_price = total_price

    if request.method == 'POST':
        full_name = request.POST.get('fullname')
        email = request.POST.get('email')
        phone = request.POST.get('phone')

        request.session['guest_info'] = {
            'full_name': full_name,
            'email': email,
            'phone': phone,
        }

        stripe.api_key = settings.STRIPE_SECRET_KEY

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'inr',
                    'product_data': {
                        'name': f'{hotel.name} - {room.room_type}',
                    },
                    'unit_amount': int(total_price * 100),  # Stripe accepts paise
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri(
                reverse('customer:booking_confirmation')
            ) + '?session_id={CHECKOUT_SESSION_ID}',

            cancel_url=request.build_absolute_uri(
                reverse('customer:room_booking_detail', args=[room_id])
            ),
        )

        request.session['room_booking'] = {
            'room_id': room_id,
            'check_in': booking_data['check_in'],
            'check_out': booking_data['check_out'],
            'guests': guests,
            'total_price': float(total_price),

        }

        return redirect(checkout_session.url, code=303)

    return render(request, 'customer/room_booking_detail.html', {
        'room': room,
        'original_price': room_price,
        'discount_amount': Decimal(0),
        'final_price': total_price,
        'booking': {
            'check_in': check_in,
            'check_out': check_out,
            'adults': guests,
            'children': 0,
        },
        'policy': policy,
        'rooms': rooms,
        'nights': nights,
        'roomprice': roomprice,
        'guests': guests,
        'tax_amount':tax_amount
    })

def booking_confirmation(request):
    session_id = request.GET.get('session_id')
    if not session_id:
        return render(request, 'customer/error.html', {'message': 'Payment session not found.'})

    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
        session = stripe.checkout.Session.retrieve(session_id)
    except Exception:
        return render(request, 'customer/error.html', {'message': 'Unable to verify payment session.'})

    if session.payment_status != 'paid':
        return render(request, 'customer/error.html', {'message': 'Payment not completed.'})

    guest_info = request.session.get('guest_info', {})
    booking_info = request.session.get('room_booking', {})
    room_id = booking_info.get('room_id')

    if not room_id:
        return render(request, 'customer/error.html', {
            'message': 'Room information missing in session. Please try booking again.'
        })

    room = get_object_or_404(RoomDetails, id=room_id)
    hotel = room.hotel

    guest = GuestInfo.objects.create(
        full_name=guest_info.get('full_name'),
        email=guest_info.get('email'),
        phone_number=guest_info.get('phone'),
    )

    booking = GuestBooking.objects.create(
        user=request.user,
        hotel=hotel,
        room=room,
        guest=guest,
        check_in=booking_info.get('check_in'),
        check_out=booking_info.get('check_out'),
        adults=booking_info.get('guests'),
        total_price=booking_info.get('total_price'),
    )

    # Clear session data
    request.session.pop('guest_info', None)
    request.session.pop('room_booking', None)

    return redirect('customer:booking_success', booking_id=booking.id)

@csrf_exempt
def stripe_success(request):
    session_id = request.GET.get('session_id')
    if not session_id:
        return render(request, 'customer/error.html', {'message': 'Missing session ID from Stripe.'})

    stripe.api_key = settings.STRIPE_SECRET_KEY
    session = stripe.checkout.Session.retrieve(session_id)

    guest_info = request.session.get('guest_info')
    room_data = request.session.get('room_booking')

    if not guest_info or not room_data:
        return render(request, 'customer/error.html', {'message': 'Booking session expired. Please re-book.'})

    room = get_object_or_404(RoomDetails, id=room_data['room_id'])
    hotel = room.hotel

    guest = GuestInfo.objects.create(
        full_name=guest_info['full_name'],
        email=guest_info['email'],
        phone_number=guest_info['phone'],
        arrival_time=guest_info['arrival_time']
    )

    booking = GuestBooking.objects.create(
        user=request.user,
        hotel=hotel,
        room=room,
        guest=guest,
        check_in=room_data['check_in'],
        check_out=room_data['check_out'],
        adults=room_data['guests'],
        total_price=room_data['total_price']
    )

    # Clear session data
    request.session.pop('guest_info', None)
    request.session.pop('room_booking', None)

    return redirect('customer:booking_confirmation', booking_id=booking.id)

@login_required
def booking_success(request, booking_id):
    booking = get_object_or_404(GuestBooking, id=booking_id, user=request.user)
    return render(request, 'customer/payment_success.html', {
        'booking': booking,
        'success_message': '🎉 Your payment was successful! Your booking has been confirmed.'
    })

def gallery(request,id):
    hotel = HotelDetails.objects.get(id=id)
    photos = hotel.hotelphotos.all()
    context = {
        'hotel':hotel,
        'photos':photos,
    }
    return render(request,'customer/gallery.html',context)

def room_gallery(request,id):
    room = RoomDetails.objects.get(id=id)
    roomphoto = room.roomphoto_set.all()
    context = {
        'roomphoto':roomphoto
    }
    return render(request,'customer/room_gallery.html',context)


def city_autocomplete(request):
    query = request.GET.get('q', '')
    if len(query) < 2:
        return JsonResponse([], safe=False)

    conn = http.client.HTTPSConnection("wft-geo-db.p.rapidapi.com")
    headers = {
        "X-RapidAPI-Key": "YOUR_RAPIDAPI_KEY",
        "X-RapidAPI-Host": "wft-geo-db.p.rapidapi.com"
    }
    conn.request("GET", f"/v1/geo/cities?namePrefix={query}&limit=10&sort=-population", headers=headers)
    res = conn.getresponse()
    data = res.read()
    cities_data = json.loads(data.decode("utf-8"))

    city_names = [f"{city['city']}, {city['country']}" for city in cities_data.get('data', [])]
    return JsonResponse(city_names, safe=False)