from django.contrib import admin
from .models import *

@admin.register(Airport)
class ShowAirport(admin.ModelAdmin):
    list_display = ['code', 'name', 'city', 'country']

@admin.register(Flight)
class ShowFlight(admin.ModelAdmin):
    list_display = ['id','flight_number', 'airline', 'departure_airport', 'arrival_airport']
    search_fields = ['id']

@admin.register(FlightDate)
class ShowFlightDate(admin.ModelAdmin):
    list_display = ['id','flight','departure_time','arrival_time','status']
    search_fields = ['id']

@admin.register(FareOption)
class ShowFareOption(admin.ModelAdmin):
    list_display = ['flight','provider','label','price']

@admin.register(PreFlight)
class ShowPreFlight(admin.ModelAdmin):
    list_display = ['flight_number','airline','departure_airport','arrival_airport']

@admin.register(FlightSchedule)
class ShowFlightSchedule(admin.ModelAdmin):
    list_display = ['flight','departure_time','arrival_time','status']

@admin.register(PreFareOption)
class ShowPreFareOption(admin.ModelAdmin):
    list_display = ['flight','provider','label','price']

admin.site.register(Traveller)

@admin.register(BusFlight)
class ShowBusFlight(admin.ModelAdmin):
    list_display = ['flight_number', 'airline', 'departure_airport', 'arrival_airport']

@admin.register(BusFlightDate)
class ShowBusFlightDate(admin.ModelAdmin):
    list_display = ['flight','departure_time','arrival_time','status']

@admin.register(BusFareOption)
class ShowBusFareOption(admin.ModelAdmin):
    list_display = ['flight','provider','label','price']

@admin.register(FirstFlight)
class ShowFirstFlight(admin.ModelAdmin):
    list_display = ['flight_number', 'airline', 'departure_airport', 'arrival_airport']

@admin.register(FirstFlightDate)
class ShowFirstFlightDate(admin.ModelAdmin):
    list_display = ['flight','departure_time','arrival_time','status']

@admin.register(FirstFareOption)
class ShowFirstFareOption(admin.ModelAdmin):
    list_display = ['price','flight','provider','label']