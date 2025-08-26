import json
import stripe
from .models import *
from decimal import Decimal
from django.conf import settings
from django.contrib import messages
from django.db.models import Case, When
from datetime import datetime, date ,timedelta
from django.http import HttpResponse,JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie,csrf_exempt



stripe.api_key = settings.STRIPE_SECRET_KEY

def get_adjusted_price(base_price, fare_type):
    if fare_type == 'student':
        return base_price * Decimal("0.9")
    elif fare_type == 'senior':
        return base_price * Decimal("0.85")
    elif fare_type == 'armed':
        return base_price * Decimal("0.8")
    elif fare_type == 'doctor':
        return base_price * Decimal("0.88")
    else:
        return base_price
def adjust_fares(fare_options, fare_type):
    adjusted_fares = []
    for fare in fare_options:
        original_price = fare.price
        if fare_type == 'student':
            adjusted_price = original_price * Decimal("0.9")
        elif fare_type == 'senior':
            adjusted_price = original_price * Decimal("0.85")
        elif fare_type == 'armed':
            adjusted_price = original_price * Decimal("0.8")
        elif fare_type == 'doctor':
            adjusted_price = original_price * Decimal("0.88")
        else:
            adjusted_price = original_price

        setattr(fare, 'adjusted_price', round(adjusted_price, 2))
        adjusted_fares.append(fare)
    return adjusted_fares
def get_duration_str(start, end):
    duration = end - start
    if isinstance(duration, timedelta):
        hours, remainder = divmod(duration.total_seconds(), 3600)
        minutes = remainder // 60
        return f"{int(hours)}h {int(minutes)}m"
    return "N/A"
def get_scheduled_flights(from_airport, to_airport, date, fare_type, filters=None):
    flights = []
    preflights = Flight.objects.filter(
        departure_airport=from_airport,
        arrival_airport=to_airport
    )

    if filters:
        airline_filter = filters.getlist('airlines')
        if airline_filter:
            preflights = preflights.filter(airline__in=airline_filter)

    for preflight in preflights:
        schedules = FlightDate.objects.filter(
            flight=preflight,
            departure_time__date=date
        )

        for schedule in schedules:
            # Filter by departure time
            if filters:
                depart_hour = schedule.departure_time.time().hour
                depart_time_filter = filters.get('depart_time')
                if depart_time_filter == 'morning' and depart_hour >= 12:
                    continue
                elif depart_time_filter == 'afternoon' and (depart_hour < 12 or depart_hour >= 18):
                    continue
                elif depart_time_filter == 'evening' and depart_hour < 18:
                    continue

            # Fare options
            schedule.duration = get_duration_str(schedule.departure_time, schedule.arrival_time)
            fare_options = FareOption.objects.filter(flight=schedule.flight)
            adjusted_fares = adjust_fares(fare_options, fare_type)

            # Filter by max price
            if filters:
                max_price = filters.get('max_price')
                if max_price:
                    try:
                        max_price_decimal = Decimal(max_price)
                        adjusted_fares = [fare for fare in adjusted_fares if fare.adjusted_price <= max_price_decimal]
                        if not adjusted_fares:
                            continue
                    except:
                        pass

            schedule.fare_options_list = adjusted_fares
            schedule.lowest_price = min([fare.adjusted_price for fare in adjusted_fares], default=None)
            flights.append(schedule)
    return flights
def get_scheduled_flights_pre(from_airport, to_airport, date, fare_type, filters=None):
    flights = []
    preflights = PreFlight.objects.filter(
        departure_airport=from_airport,
        arrival_airport=to_airport
    )

    if filters:
        airline_filter = filters.getlist('airlines')
        if airline_filter:
            preflights = preflights.filter(airline__in=airline_filter)

    for preflight in preflights:
        schedules = FlightSchedule.objects.filter(
            flight=preflight,
            departure_time__date=date
        )

        for schedule in schedules:
            # Filter by departure time
            if filters:
                depart_hour = schedule.departure_time.time().hour
                depart_time_filter = filters.get('depart_time')
                if depart_time_filter == 'morning' and depart_hour >= 12:
                    continue
                elif depart_time_filter == 'afternoon' and (depart_hour < 12 or depart_hour >= 18):
                    continue
                elif depart_time_filter == 'evening' and depart_hour < 18:
                    continue

            # Fare options
            schedule.duration = get_duration_str(schedule.departure_time, schedule.arrival_time)
            fare_options = PreFareOption.objects.filter(flight=schedule.flight)
            adjusted_fares = adjust_fares(fare_options, fare_type)

            # Filter by max price
            if filters:
                max_price = filters.get('max_price')
                if max_price:
                    try:
                        max_price_decimal = Decimal(max_price)
                        adjusted_fares = [fare for fare in adjusted_fares if fare.adjusted_price <= max_price_decimal]
                        if not adjusted_fares:
                            continue
                    except:
                        pass

            schedule.fare_options_list = adjusted_fares
            schedule.lowest_price = min([fare.adjusted_price for fare in adjusted_fares], default=None)
            flights.append(schedule)

    return flights
def get_scheduled_flights_bus(from_airport, to_airport, date, fare_type, filters=None):
    flights = []
    preflights = BusFlight.objects.filter(
        departure_airport=from_airport,
        arrival_airport=to_airport
    )

    if filters:
        airline_filter = filters.getlist('airlines')
        if airline_filter:
            preflights = preflights.filter(airline__in=airline_filter)

    for preflight in preflights:
        schedules = BusFlightDate.objects.filter(
            flight=preflight,
            departure_time__date=date
        )

        for schedule in schedules:
            # Filter by departure time
            if filters:
                depart_hour = schedule.departure_time.time().hour
                depart_time_filter = filters.get('depart_time')
                if depart_time_filter == 'morning' and depart_hour >= 12:
                    continue
                elif depart_time_filter == 'afternoon' and (depart_hour < 12 or depart_hour >= 18):
                    continue
                elif depart_time_filter == 'evening' and depart_hour < 18:
                    continue

            # Fare options
            schedule.duration = get_duration_str(schedule.departure_time, schedule.arrival_time)
            fare_options = BusFareOption.objects.filter(flight=schedule.flight)
            adjusted_fares = adjust_fares(fare_options, fare_type)

            # Filter by max price
            if filters:
                max_price = filters.get('max_price')
                if max_price:
                    try:
                        max_price_decimal = Decimal(max_price)
                        adjusted_fares = [fare for fare in adjusted_fares if fare.adjusted_price <= max_price_decimal]
                        if not adjusted_fares:
                            continue
                    except:
                        pass

            schedule.fare_options_list = adjusted_fares
            schedule.lowest_price = min([fare.adjusted_price for fare in adjusted_fares], default=None)
            flights.append(schedule)

    return flights
def get_scheduled_flights_first(from_airport, to_airport, date, fare_type, filters=None):
    flights = []
    preflights = FirstFlight.objects.filter(
        departure_airport=from_airport,
        arrival_airport=to_airport
    )

    if filters:
        airline_filter = filters.getlist('airlines')
        if airline_filter:
            preflights = preflights.filter(airline__in=airline_filter)

    for preflight in preflights:
        schedules = FirstFlightDate.objects.filter(
            flight=preflight,
            departure_time__date=date
        )

        for schedule in schedules:
            # Filter by departure time
            if filters:
                depart_hour = schedule.departure_time.time().hour
                depart_time_filter = filters.get('depart_time')
                if depart_time_filter == 'morning' and depart_hour >= 12:
                    continue
                elif depart_time_filter == 'afternoon' and (depart_hour < 12 or depart_hour >= 18):
                    continue
                elif depart_time_filter == 'evening' and depart_hour < 18:
                    continue

            # Fare options
            schedule.duration = get_duration_str(schedule.departure_time, schedule.arrival_time)
            fare_options = FirstFareOption.objects.filter(flight=schedule.flight)
            adjusted_fares = adjust_fares(fare_options, fare_type)

            # Filter by max price
            if filters:
                max_price = filters.get('max_price')
                if max_price:
                    try:
                        max_price_decimal = Decimal(max_price)
                        adjusted_fares = [fare for fare in adjusted_fares if fare.adjusted_price <= max_price_decimal]
                        if not adjusted_fares:
                            continue
                    except:
                        pass

            schedule.fare_options_list = adjusted_fares
            schedule.lowest_price = min([fare.adjusted_price for fare in adjusted_fares], default=None)
            flights.append(schedule)

    return flights

def flight_home(request):
    today = date.today().isoformat()

    if request.method == 'POST':
        trip_type = request.POST.get('trip_type')
        travel_class = request.POST.get('travel_class')

        request.session['trip_type'] = trip_type
        request.session['fare_type'] = request.POST.get('fare_type')
        request.session['travellers'] = request.POST.get('travellers')
        request.session['adults'] = request.POST.get('adults')
        request.session['children'] = request.POST.get('children')
        request.session['infants'] = request.POST.get('infants')
        request.session['travel_class'] = travel_class
        request.session['fare_type'] = request.POST.get('fare_type', 'regular')
        fare = request.session.get('fare_type')

        for key in ['from_city_1', 'to_city_1', 'depart_1', 'return_date', 'multi_segments']:
            request.session.pop(key, None)

        if trip_type == 'multi_city':
            segments = []
            index = 1
            while True:
                from_city = request.POST.get(f'from_city_{index}')
                to_city = request.POST.get(f'to_city_{index}')
                depart = request.POST.get(f'depart_{index}')
                if not from_city or not to_city or not depart:
                    break
                segments.append({'from': from_city, 'to': to_city, 'depart': depart})
                index += 1
            request.session['multi_segments'] = segments
        else:
            request.session['from_city_1'] = request.POST.get('from_city_1')
            request.session['to_city_1'] = request.POST.get('to_city_1')
            request.session['depart_1'] = request.POST.get('depart_1')
            request.session['return_date'] = request.POST.get('return_date')

        # Check if special redirect is needed
        if travel_class == 'Premium Economy':
            return redirect('flight:premium_options')
        if travel_class=='Business':
            return redirect('flight:bus_options')
        if travel_class=='First Class':
            return redirect('flight:first_options')
        # Normal redirect to results
        return redirect('flight:show')

    return render(request, 'flight/home.html', {
        'today': today,
    })

def show(request):
    trip_type = request.session.get('trip_type')
    fare_type = request.session.get('fare_type', 'regular')

    context = {
        'trip_type': trip_type,
        'fare_type': fare_type,
        'travellers': request.session.get('travellers'),
        'adults': request.session.get('adults'),
        'children': request.session.get('children'),
        'infants': request.session.get('infants'),
        'travel_class': request.session.get('travel_class'),
    }

    filters = request.GET  # Filtering inputs

    if trip_type == 'multi_city':
        segments = request.session.get('multi_segments', [])
        context['segments'] = segments
        flights_segments = []

        for segment in segments:
            from_airport = Airport.objects.filter(city__iexact=segment['from']).first()
            to_airport = Airport.objects.filter(city__iexact=segment['to']).first()

            try:
                depart_date = datetime.strptime(segment['depart'], '%Y-%m-%d').date()
            except ValueError:
                depart_date = None

            flights = get_scheduled_flights(from_airport, to_airport, depart_date, fare_type, filters) \
                if (from_airport and to_airport and depart_date) else []

            flights_segments.append({
                'from_airport': from_airport,
                'to_airport': to_airport,
                'depart': segment['depart'],
                'flights': flights
            })

        context['flights_segments'] = flights_segments

    else:
        from_city = request.session.get('from_city_1')
        to_city = request.session.get('to_city_1')
        depart_date_str = request.session.get('depart_1')
        return_date_str = request.session.get('return_date')

        context.update({
            'from_city': from_city,
            'to_city': to_city,
            'depart_date': depart_date_str,
            'return_date': return_date_str if trip_type == 'roundtrip' else '',
        })

        from_airport = Airport.objects.filter(city__iexact=from_city).first()
        to_airport = Airport.objects.filter(city__iexact=to_city).first()

        context['from_airport'] = from_airport
        context['to_airport'] = to_airport

        try:
            depart_date = datetime.strptime(depart_date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            depart_date = None

        flights_depart = get_scheduled_flights(from_airport, to_airport, depart_date, fare_type, filters) \
            if (from_airport and to_airport and depart_date) else []

        flights_return = []
        if trip_type == 'roundtrip' and return_date_str:
            try:
                return_date = datetime.strptime(return_date_str, '%Y-%m-%d').date()
                flights_return = get_scheduled_flights(to_airport, from_airport, return_date, fare_type, filters)
            except (ValueError, TypeError):
                flights_return = []

        context['flights_depart'] = flights_depart
        context['flights_return'] = flights_return

    # Provide unique airline list for filters
    context['airlines'] = Flight.objects.values_list('airline', flat=True).distinct()
    context['selected_airlines'] = request.GET.getlist('airlines')
    context['selected_depart_time'] = request.GET.get('depart_time')
    context['selected_max_price'] = request.GET.get('max_price')
    context['selected_stops'] = request.GET.getlist('stops')

    return render(request, "flight/eco_flights_show.html", context)
def premium_option(request):
    trip_type = request.session.get('trip_type')
    fare_type = request.session.get('fare_type', 'regular')

    context = {
        'trip_type': trip_type,
        'fare_type': fare_type,
        'travellers': request.session.get('travellers'),
        'adults': request.session.get('adults'),
        'children': request.session.get('children'),
        'infants': request.session.get('infants'),
        'travel_class': request.session.get('travel_class'),
    }

    filters = request.GET  # Filtering inputs

    if trip_type == 'multi_city':
        segments = request.session.get('multi_segments', [])
        context['segments'] = segments
        flights_segments = []

        for segment in segments:
            from_airport = Airport.objects.filter(city__iexact=segment['from']).first()
            to_airport = Airport.objects.filter(city__iexact=segment['to']).first()

            try:
                depart_date = datetime.strptime(segment['depart'], '%Y-%m-%d').date()
            except ValueError:
                depart_date = None

            flights = get_scheduled_flights_pre(from_airport, to_airport, depart_date, fare_type, filters) \
                if (from_airport and to_airport and depart_date) else []

            flights_segments.append({
                'from_airport': from_airport,
                'to_airport': to_airport,
                'depart': segment['depart'],
                'flights': flights
            })

        context['flights_segments'] = flights_segments

    else:
        from_city = request.session.get('from_city_1')
        to_city = request.session.get('to_city_1')
        depart_date_str = request.session.get('depart_1')
        return_date_str = request.session.get('return_date')

        context.update({
            'from_city': from_city,
            'to_city': to_city,
            'depart_date': depart_date_str,
            'return_date': return_date_str if trip_type == 'roundtrip' else '',
        })

        from_airport = Airport.objects.filter(city__iexact=from_city).first()
        to_airport = Airport.objects.filter(city__iexact=to_city).first()

        context['from_airport'] = from_airport
        context['to_airport'] = to_airport

        try:
            depart_date = datetime.strptime(depart_date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            depart_date = None

        flights_depart = get_scheduled_flights_pre(from_airport, to_airport, depart_date, fare_type, filters) \
            if (from_airport and to_airport and depart_date) else []

        flights_return = []
        if trip_type == 'roundtrip' and return_date_str:
            try:
                return_date = datetime.strptime(return_date_str, '%Y-%m-%d').date()
                flights_return = get_scheduled_flights_pre(to_airport, from_airport, return_date, fare_type, filters)
            except (ValueError, TypeError):
                flights_return = []

        context['flights_depart'] = flights_depart
        context['flights_return'] = flights_return

    # Provide unique airline list for filters
    context['airlines'] = Flight.objects.values_list('airline', flat=True).distinct()
    context['selected_airlines'] = request.GET.getlist('airlines')
    context['selected_depart_time'] = request.GET.get('depart_time')
    context['selected_max_price'] = request.GET.get('max_price')
    context['selected_stops'] = request.GET.getlist('stops')
    return render(request, "flight/pre_flights_show.html", context)
def bus_option(request):
    trip_type = request.session.get('trip_type')
    fare_type = request.session.get('fare_type', 'regular')

    context = {
        'trip_type': trip_type,
        'fare_type': fare_type,
        'travellers': request.session.get('travellers'),
        'adults': request.session.get('adults'),
        'children': request.session.get('children'),
        'infants': request.session.get('infants'),
        'travel_class': request.session.get('travel_class'),
    }

    filters = request.GET  # Filtering inputs

    if trip_type == 'multi_city':
        segments = request.session.get('multi_segments', [])
        context['segments'] = segments
        flights_segments = []

        for segment in segments:
            from_airport = Airport.objects.filter(city__iexact=segment['from']).first()
            to_airport = Airport.objects.filter(city__iexact=segment['to']).first()

            try:
                depart_date = datetime.strptime(segment['depart'], '%Y-%m-%d').date()
            except ValueError:
                depart_date = None

            flights = get_scheduled_flights_bus(from_airport, to_airport, depart_date, fare_type, filters) \
                if (from_airport and to_airport and depart_date) else []

            flights_segments.append({
                'from_airport': from_airport,
                'to_airport': to_airport,
                'depart': segment['depart'],
                'flights': flights
            })

        context['flights_segments'] = flights_segments

    else:
        from_city = request.session.get('from_city_1')
        to_city = request.session.get('to_city_1')
        depart_date_str = request.session.get('depart_1')
        return_date_str = request.session.get('return_date')

        context.update({
            'from_city': from_city,
            'to_city': to_city,
            'depart_date': depart_date_str,
            'return_date': return_date_str if trip_type == 'roundtrip' else '',
        })

        from_airport = Airport.objects.filter(city__iexact=from_city).first()
        to_airport = Airport.objects.filter(city__iexact=to_city).first()

        context['from_airport'] = from_airport
        context['to_airport'] = to_airport

        try:
            depart_date = datetime.strptime(depart_date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            depart_date = None

        flights_depart = get_scheduled_flights_bus(from_airport, to_airport, depart_date, fare_type, filters) \
            if (from_airport and to_airport and depart_date) else []

        flights_return = []
        if trip_type == 'roundtrip' and return_date_str:
            try:
                return_date = datetime.strptime(return_date_str, '%Y-%m-%d').date()
                flights_return = get_scheduled_flights_bus(to_airport, from_airport, return_date, fare_type, filters)
            except (ValueError, TypeError):
                flights_return = []

        context['flights_depart'] = flights_depart
        context['flights_return'] = flights_return

    # Provide unique airline list for filters
    context['airlines'] = Flight.objects.values_list('airline', flat=True).distinct()
    context['selected_airlines'] = request.GET.getlist('airlines')
    context['selected_depart_time'] = request.GET.get('depart_time')
    context['selected_max_price'] = request.GET.get('max_price')
    context['selected_stops'] = request.GET.getlist('stops')
    return render(request, "flight/bus_flights_show.html", context)
def first_option(request):
    trip_type = request.session.get('trip_type')
    fare_type = request.session.get('fare_type', 'regular')

    context = {
        'trip_type': trip_type,
        'fare_type': fare_type,
        'travellers': request.session.get('travellers'),
        'adults': request.session.get('adults'),
        'children': request.session.get('children'),
        'infants': request.session.get('infants'),
        'travel_class': request.session.get('travel_class'),
    }

    filters = request.GET  # Filtering inputs

    if trip_type == 'multi_city':
        segments = request.session.get('multi_segments', [])
        context['segments'] = segments
        flights_segments = []

        for segment in segments:
            from_airport = Airport.objects.filter(city__iexact=segment['from']).first()
            to_airport = Airport.objects.filter(city__iexact=segment['to']).first()

            try:
                depart_date = datetime.strptime(segment['depart'], '%Y-%m-%d').date()
            except ValueError:
                depart_date = None

            flights = get_scheduled_flights_first(from_airport, to_airport, depart_date, fare_type, filters) \
                if (from_airport and to_airport and depart_date) else []

            flights_segments.append({
                'from_airport': from_airport,
                'to_airport': to_airport,
                'depart': segment['depart'],
                'flights': flights
            })

        context['flights_segments'] = flights_segments

    else:
        from_city = request.session.get('from_city_1')
        to_city = request.session.get('to_city_1')
        depart_date_str = request.session.get('depart_1')
        return_date_str = request.session.get('return_date')

        context.update({
            'from_city': from_city,
            'to_city': to_city,
            'depart_date': depart_date_str,
            'return_date': return_date_str if trip_type == 'roundtrip' else '',
        })

        from_airport = Airport.objects.filter(city__iexact=from_city).first()
        to_airport = Airport.objects.filter(city__iexact=to_city).first()

        context['from_airport'] = from_airport
        context['to_airport'] = to_airport

        try:
            depart_date = datetime.strptime(depart_date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            depart_date = None

        flights_depart = get_scheduled_flights_first(from_airport, to_airport, depart_date, fare_type, filters) \
            if (from_airport and to_airport and depart_date) else []

        flights_return = []
        if trip_type == 'roundtrip' and return_date_str:
            try:
                return_date = datetime.strptime(return_date_str, '%Y-%m-%d').date()
                flights_return = get_scheduled_flights_first(to_airport, from_airport, return_date, fare_type, filters)
            except (ValueError, TypeError):
                flights_return = []

        context['flights_depart'] = flights_depart
        context['flights_return'] = flights_return

    # Provide unique airline list for filters
    context['airlines'] = Flight.objects.values_list('airline', flat=True).distinct()
    context['selected_airlines'] = request.GET.getlist('airlines')
    context['selected_depart_time'] = request.GET.get('depart_time')
    context['selected_max_price'] = request.GET.get('max_price')
    context['selected_stops'] = request.GET.getlist('stops')
    return render(request, "flight/first_flights_show.html", context)

def book_flight(request):
    if request.method == 'POST':
        selected_flights = {}
        depart_flight = request.POST.get('depart_flight')
        return_flight = request.POST.get('return_flight')

        if depart_flight:
            selected_flights['depart'] = depart_flight

        if return_flight:
            selected_flights['return'] = return_flight

        for key in request.POST:
            if key.startswith('segment_'):
                selected_flights[key] = request.POST[key]

        # Save selected flights in session
        request.session['selected_flights'] = selected_flights
    fare_type = request.session.get('fare_type', 'regular')

    adults = int(request.session.get('adults', 0))
    children = int(request.session.get('children', 0))
    infants = int(request.session.get('infants', 0))
    segments = []
    total_price = Decimal(0)

    for key, flight_id in request.POST.items():
        if key.startswith("segment_") and flight_id.isdigit():
            fare_key = f"fare-{flight_id}"
            fare_id = request.POST.get(fare_key)
            if not fare_id or not fare_id.isdigit():
                continue
            flight = get_object_or_404(FlightDate, id=flight_id)
            fare = get_object_or_404(FareOption, id=fare_id, flight=flight.flight)
            fare_options = FareOption.objects.filter(flight=flight.flight)
            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price
            adjusted_price = get_adjusted_price(base_price, fare_type)

            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )
            print(total_price)
            segments.append({
                "flight": flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
                'totalprice':total_price,
                'adults':adults,
                'children':children,
                'infants':infants,
            })

    depart_id = request.POST.get('depart_flight')
    return_id = request.POST.get('return_flight')
    if depart_id and depart_id.isdigit():
        fare_id = request.POST.get(f"fare-{depart_id}")
        if fare_id and fare_id.isdigit():
            depart_flight = get_object_or_404(FlightDate, id=depart_id)
            fare = get_object_or_404(FareOption, id=fare_id, flight=depart_flight.flight)
            fare_options = FareOption.objects.filter(flight=depart_flight.flight)
            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price

            adjusted_price = get_adjusted_price(base_price, fare_type)
            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )
            print(total_price)
            segments.append({
                "flight": depart_flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
                'totalprice': total_price,
                'adults': adults,
                'children': children,
                'infants': infants,
            })
    if return_id and return_id.isdigit():
        fare_id = request.POST.get(f"fare-{return_id}")
        if fare_id and fare_id.isdigit():
            return_flight = get_object_or_404(FlightDate, id=return_id)
            fare = get_object_or_404(FareOption, id=fare_id, flight=return_flight.flight)
            fare_options = FareOption.objects.filter(flight=return_flight.flight)

            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price
            adjusted_price = get_adjusted_price(base_price, fare_type)
            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )
            print(total_price)
            segments.append({
                "flight": return_flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
                'totalprice': total_price,
                'adults': adults,
                'children': children,
                'infants': infants,
            })
    if not segments:
        return redirect('flight:show')
    if request.method == 'POST' and request.POST:
        request.session['selected_flight_data'] = dict(request.POST.items())
    if not request.POST and 'selected_flight_data' in request.session:
        request.POST = request.POST.copy()
        request.POST.update(request.session['selected_flight_data'])
    context = {
        "segments": segments,
        "totalprice": total_price,
        "adults": adults,
        "children": children,
        "infants": infants,
    }
    return render(request, 'flight/eco_book_page.html', context)
def book_page(request):
    if request.method == 'POST':
        selected_flights = {}
        depart_flight = request.POST.get('depart_flight')
        return_flight = request.POST.get('return_flight')
        if depart_flight:
            selected_flights['depart'] = depart_flight

        if return_flight:
            selected_flights['return'] = return_flight

        # Handle multicity (e.g., segment_1, segment_2, segment_3...)
        for key in request.POST:
            if key.startswith('segment_'):
                selected_flights[key] = request.POST[key]

        # Save selected flights in session
        request.session['selected_flights'] = selected_flights
    fare_type = request.session.get('fare_type', 'regular')

    adults = int(request.session.get('adults', 0))
    children = int(request.session.get('children', 0))
    infants = int(request.session.get('infants', 0))
    segments = []
    total_price = Decimal(0)

    for key, flight_id in request.POST.items():
        if key.startswith("segment_") and flight_id.isdigit():
            fare_key = f"fare-{flight_id}"
            fare_id = request.POST.get(fare_key)
            if not fare_id or not fare_id.isdigit():
                continue
            flight = get_object_or_404(FlightSchedule, id=flight_id)
            fare = get_object_or_404(PreFareOption, id=fare_id, flight=flight.flight)
            fare_options = PreFareOption.objects.filter(flight=flight.flight)
            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price
            adjusted_price = get_adjusted_price(base_price, fare_type)

            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })

    depart_id = request.POST.get('depart_flight')
    return_id = request.POST.get('return_flight')
    if depart_id and depart_id.isdigit():
        fare_id = request.POST.get(f"fare-{depart_id}")
        if fare_id and fare_id.isdigit():
            depart_flight = get_object_or_404(FlightSchedule, id=depart_id)
            fare = get_object_or_404(PreFareOption, id=fare_id, flight=depart_flight.flight)
            fare_options = PreFareOption.objects.filter(flight=depart_flight.flight)
            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price

            adjusted_price = get_adjusted_price(base_price, fare_type)
            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": depart_flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })
    if return_id and return_id.isdigit():
        fare_id = request.POST.get(f"fare-{return_id}")
        if fare_id and fare_id.isdigit():
            return_flight = get_object_or_404(FlightSchedule, id=return_id)
            fare = get_object_or_404(PreFareOption, id=fare_id, flight=return_flight.flight)
            fare_options = PreFareOption.objects.filter(flight=return_flight.flight)

            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price
            adjusted_price = get_adjusted_price(base_price, fare_type)
            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": return_flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })
    if not segments:
        return redirect('flight:premium_options')
    if request.method == 'POST' and request.POST:
        request.session['selected_flight_data'] = dict(request.POST.items())
    if not request.POST and 'selected_flight_data' in request.session:
        request.POST = request.POST.copy()
        request.POST.update(request.session['selected_flight_data'])
    context = {
        "segments": segments,
        "totalprice": total_price,
        "adults": adults,
        "children": children,
        "infants": infants,
    }
    return render(request, 'flight/pre_book_page.html', context)
def bus_book_page(request):
    if request.method == 'POST':
        selected_flights = {}
        depart_flight = request.POST.get('depart_flight')
        return_flight = request.POST.get('return_flight')

        if depart_flight:
            selected_flights['depart'] = depart_flight

        if return_flight:
            selected_flights['return'] = return_flight

        # Handle multicity (e.g., segment_1, segment_2, segment_3...)
        for key in request.POST:
            if key.startswith('segment_'):
                selected_flights[key] = request.POST[key]

        # Save selected flights in session
        request.session['selected_flights'] = selected_flights
    fare_type = request.session.get('fare_type', 'regular')

    adults = int(request.session.get('adults', 0))
    children = int(request.session.get('children', 0))
    infants = int(request.session.get('infants', 0))
    segments = []
    total_price = Decimal(0)

    for key, flight_id in request.POST.items():
        if key.startswith("segment_") and flight_id.isdigit():
            fare_key = f"fare-{flight_id}"
            fare_id = request.POST.get(fare_key)
            if not fare_id or not fare_id.isdigit():
                continue
            flight = get_object_or_404(BusFlightDate, id=flight_id)
            fare = get_object_or_404(BusFareOption, id=fare_id, flight=flight.flight)
            fare_options = BusFareOption.objects.filter(flight=flight.flight)
            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price
            adjusted_price = get_adjusted_price(base_price, fare_type)

            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })

    depart_id = request.POST.get('depart_flight')
    return_id = request.POST.get('return_flight')
    if depart_id and depart_id.isdigit():
        fare_id = request.POST.get(f"fare-{depart_id}")
        if fare_id and fare_id.isdigit():
            depart_flight = get_object_or_404(BusFlightDate, id=depart_id)
            fare = get_object_or_404(BusFareOption, id=fare_id, flight=depart_flight.flight)
            fare_options = BusFareOption.objects.filter(flight=depart_flight.flight)
            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price

            adjusted_price = get_adjusted_price(base_price, fare_type)
            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": depart_flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })
    if return_id and return_id.isdigit():
        fare_id = request.POST.get(f"fare-{return_id}")
        if fare_id and fare_id.isdigit():
            return_flight = get_object_or_404(BusFlightDate, id=return_id)
            fare = get_object_or_404(BusFareOption, id=fare_id, flight=return_flight.flight)
            fare_options = BusFareOption.objects.filter(flight=return_flight.flight)

            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price
            adjusted_price = get_adjusted_price(base_price, fare_type)
            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": return_flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })
    if not segments:
        return redirect('flight:bus_options')
    if request.method == 'POST' and request.POST:
        request.session['selected_flight_data'] = dict(request.POST.items())
    if not request.POST and 'selected_flight_data' in request.session:
        request.POST = request.POST.copy()
        request.POST.update(request.session['selected_flight_data'])
    context = {
        "segments": segments,
        "totalprice": total_price,
        "adults": adults,
        "children": children,
        "infants": infants,
    }
    return render(request, 'flight/first_book_page.html', context)
def first_book_page(request):
    if request.method == 'POST':
        selected_flights = {}
        depart_flight = request.POST.get('depart_flight')
        return_flight = request.POST.get('return_flight')

        if depart_flight:
            selected_flights['depart'] = depart_flight

        if return_flight:
            selected_flights['return'] = return_flight

        # Handle multicity (e.g., segment_1, segment_2, segment_3...)
        for key in request.POST:
            if key.startswith('segment_'):
                selected_flights[key] = request.POST[key]

        # Save selected flights in session
        request.session['selected_flights'] = selected_flights
    fare_type = request.session.get('fare_type', 'regular')

    adults = int(request.session.get('adults', 0))
    children = int(request.session.get('children', 0))
    infants = int(request.session.get('infants', 0))
    segments = []
    total_price = Decimal(0)

    for key, flight_id in request.POST.items():
        if key.startswith("segment_") and flight_id.isdigit():
            fare_key = f"fare-{flight_id}"
            fare_id = request.POST.get(fare_key)
            if not fare_id or not fare_id.isdigit():
                continue
            flight = get_object_or_404(FirstFlightDate, id=flight_id)
            fare = get_object_or_404(FirstFareOption, id=fare_id, flight=flight.flight)
            fare_options = FirstFareOption.objects.filter(flight=flight.flight)
            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price
            adjusted_price = get_adjusted_price(base_price, fare_type)

            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })

    depart_id = request.POST.get('depart_flight')
    return_id = request.POST.get('return_flight')
    if depart_id and depart_id.isdigit():
        fare_id = request.POST.get(f"fare-{depart_id}")
        if fare_id and fare_id.isdigit():
            depart_flight = get_object_or_404(FirstFlightDate, id=depart_id)
            fare = get_object_or_404(FirstFareOption, id=fare_id, flight=depart_flight.flight)
            fare_options = FirstFareOption.objects.filter(flight=depart_flight.flight)
            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price

            adjusted_price = get_adjusted_price(base_price, fare_type)
            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": depart_flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })
    if return_id and return_id.isdigit():
        fare_id = request.POST.get(f"fare-{return_id}")
        if fare_id and fare_id.isdigit():
            return_flight = get_object_or_404(FirstFlightDate, id=return_id)
            fare = get_object_or_404(FirstFareOption, id=fare_id, flight=return_flight.flight)
            fare_options = FirstFareOption.objects.filter(flight=return_flight.flight)

            for fareopt in fare_options:
                fareopt.adjusted_price = int(get_adjusted_price(fareopt.price, fare_type))
            base_price = fare.price
            adjusted_price = get_adjusted_price(base_price, fare_type)
            total_price += (
                    adjusted_price * adults +
                    adjusted_price * Decimal("0.75") * children +
                    adjusted_price * Decimal("0.10") * infants
            )

            segments.append({
                "flight": return_flight,
                "fare": fare,
                "price": int(adjusted_price),
                "fareoption": fare_options,
            })
    if not segments:
        return redirect('flight:first_options')
    if request.method == 'POST' and request.POST:
        request.session['selected_flight_data'] = dict(request.POST.items())
    if not request.POST and 'selected_flight_data' in request.session:
        request.POST = request.POST.copy()
        request.POST.update(request.session['selected_flight_data'])
    context = {
        "segments": segments,
        "totalprice": total_price,
        "adults": adults,
        "children": children,
        "infants": infants,
    }
    return render(request, 'flight/first_book_page.html', context)


def submit_travellers(request):
    if request.method == "POST":
        total_price = request.POST.get("totalPrice")
        request.session["total_price"] = total_price

        adults = int(request.POST.get("adults"))
        children = int(request.POST.get("children"))
        infants = int(request.POST.get("infants"))

        passenger_data = []

        for i in range(adults):
            data = {
                "type": "Adult",
                "first_name": request.POST.get(f'adult_first_name_{i}'),
                "last_name": request.POST.get(f'adult_last_name_{i}'),
                "gender": request.POST.get(f'adult_gender_{i}'),
                "phone": request.POST.get(f'adult_phone_{i}'),
                "email": request.POST.get(f'adult_email_{i}'),
            }
            Traveller.objects.create(**data)
            passenger_data.append(data)

        for i in range(children):
            data = {
                "type": "Child",
                "first_name": request.POST.get(f'child_first_name_{i}'),
                "last_name": request.POST.get(f'child_last_name_{i}'),
                "gender": request.POST.get(f'child_gender_{i}')
            }
            Traveller.objects.create(**data)
            passenger_data.append(data)

        for i in range(infants):
            data = {
                "type": "Infant",
                "first_name": request.POST.get(f'infant_first_name_{i}'),
                "last_name": request.POST.get(f'infant_last_name_{i}'),
                "gender": request.POST.get(f'infant_gender_{i}'),
                "dob": request.POST.get(f'infant_dob_{i}')
            }
            Traveller.objects.create(**data)
            passenger_data.append(data)

        # Store all passengers in session
        request.session["passengers"] = passenger_data

        # Redirect as per class
        travel_class = request.session.get('travel_class')
        if travel_class == 'Premium Economy':
            return redirect('flight:success_page')
        if travel_class == 'Economy/Premium Economy':
            return redirect('flight:eco_success_page')
        if travel_class == 'Business':
            return redirect('flight:bus_success_page')
        if travel_class == 'First Class':
            return redirect('flight:first_success_page')



def build_success_context(request, model_class, template_name, seat_row_range):
    total_price = request.session.get("total_price")

    print(total_price)
    adults = int(request.session.get("adults", 0))
    children = int(request.session.get("children", 0))
    infants = int(request.session.get("infants", 0))
    total_travellers = adults + children

    selected_flights = request.session.get('selected_flights', {})
    flight_ids = list(selected_flights.values())

    order = Case(*[When(id=pk, then=pos) for pos, pk in enumerate(flight_ids)])
    flights = model_class.objects.filter(id__in=flight_ids).order_by(order)

    context = {
        'total_price': total_price,
        'total_travellers': total_travellers,
        "STRIPE_PUBLIC_KEY": settings.STRIPE_PUBLIC_KEY,
        'flight_ids': flight_ids,
        'flights': flights,
        'seat_rows': seat_row_range,
    }

    return render(request, template_name, context)
def eco_success_page(request):
    return build_success_context(request, FlightDate, 'flight/eco_seat_booking.html', range(1, 15))
def success_page(request):
    return build_success_context(request,FlightSchedule, 'flight/eco_seat_booking.html', range(1, 15))
def bus_success_page(request):
    return build_success_context(request, BusFlightDate, 'flight/eco_seat_booking.html', range(1, 15))
def first_success_page(request):
    return build_success_context(request, FirstFlightDate, 'flight/eco_seat_booking.html', range(1, 15))

@csrf_exempt
def create_checkout_session(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            selected_seats_by_flight = data.get("selected_seats_by_flight", {})
            total_price = data.get("total_price")

            request.session['selected_seats_by_flight'] = selected_seats_by_flight
            request.session['finalprice'] = total_price
            total_price = request.session.get("finalprice")
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'inr',
                        'product_data': {
                            'name': 'Flight booking',
                        },
                        'unit_amount': int(total_price * 100),
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=request.build_absolute_uri('/flight/success-payment/'),
                cancel_url=request.build_absolute_uri('/flight/cancel/'),
            )

            return JsonResponse({'id': checkout_session.id})

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Invalid request'}, status=400)

def success_payment(request):
    passengers = request.session.get("passengers", [])
    adults = int(request.session.get("adults", 0))
    children = int(request.session.get("children", 0))
    infants = int(request.session.get("infants", 0))

    selected_seats_by_flight = request.session.get("selected_seats_by_flight", {})
    total_travellers = adults + children
    selected_flights = request.session.get('selected_flights', {})
    flight_ids = list(selected_flights.values())
    order = Case(*[When(id=pk, then=id) for id, pk in enumerate(flight_ids)])
    flights = FlightDate.objects.filter(id__in=flight_ids).order_by(order)
    total_price = request.session.get("finalprice")

    context = {
        'total_price': total_price,
        'total_travellers': total_travellers,
        'selected_seats_by_flight': selected_seats_by_flight,
        'flights': flights,
        "passengers": passengers,
    }
    return render(request, 'flight/success_payment.html', context)

@ensure_csrf_cookie
def keepalive(request):
    return JsonResponse({'status': 'alive'})
