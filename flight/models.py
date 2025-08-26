from django.db import models
from datetime import timedelta


class Airport(models.Model):
    code = models.CharField(max_length=5, unique=True)
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100,null=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

class Flight(models.Model):
    flight_number = models.CharField(max_length=10, unique=True)
    airline = models.CharField(max_length=100)
    departure_airport = models.ForeignKey(Airport, related_name='departures', on_delete=models.CASCADE)
    arrival_airport = models.ForeignKey(Airport, related_name='arrivals', on_delete=models.CASCADE)
    def __str__(self):
        return f"{self.flight_number} ({self.departure_airport} → {self.arrival_airport})"
class FareOption(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='fare_options')
    provider = models.CharField(max_length=100)  # e.g. "MakeMyTrip", "IndiGo"
    label = models.CharField(max_length=100)  # e.g. "SALE", "MMTSPECIAL", "SAVER"
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')
    cabin_baggage_kg = models.IntegerField(default=7)
    checkin_baggage_kg = models.IntegerField(default=15)
    cancellation_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    date_change_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    free_date_change = models.BooleanField(default=False)
    chargeable_seats = models.BooleanField(default=True)
    chargeable_meals = models.BooleanField(default=True)
    meals_info_available = models.BooleanField(default=False)
    offer_description = models.CharField(max_length=255, blank=True, null=True)
    benefit_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.label} ({self.price} {self.currency}) for flight {self.flight}"
class FlightDate(models.Model):
    flight = models.ForeignKey(Flight, related_name='preschedules', on_delete=models.CASCADE)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'),
        ('boarding', 'Boarding'),
        ('departed', 'Departed'),
        ('arrived', 'Arrived'),
        ('delayed', 'Delayed'),
        ('cancelled', 'Cancelled')
    ], default='scheduled')

    def __str__(self):
        return f"{self.flight.flight_number} - {self.departure_time.strftime('%Y-%m-%d %H:%M')}"

    def get_duration(self):
        duration = self.arrival_time - self.departure_time
        if isinstance(duration, timedelta):
            hours, remainder = divmod(duration.total_seconds(), 3600)
            minutes = remainder // 60
            return f"{int(hours)}h {int(minutes)}m"
        return "N/A"


class PreFlight(models.Model):
    flight_number = models.CharField(max_length=10)
    airline = models.CharField(max_length=100)
    departure_airport = models.ForeignKey('Airport', related_name='predepartures', on_delete=models.CASCADE)
    arrival_airport = models.ForeignKey('Airport', related_name='prearrivals', on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.flight_number} ({self.departure_airport} → {self.arrival_airport})"
class FlightSchedule(models.Model):
    flight = models.ForeignKey(PreFlight, related_name='preschedules', on_delete=models.CASCADE)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'),
        ('boarding', 'Boarding'),
        ('departed', 'Departed'),
        ('arrived', 'Arrived'),
        ('delayed', 'Delayed'),
        ('cancelled', 'Cancelled')
    ], default='scheduled')

    def __str__(self):
        return f"{self.flight.flight_number} - {self.departure_time.strftime('%Y-%m-%d %H:%M')}"

    def get_duration(self):
        duration = self.arrival_time - self.departure_time
        if isinstance(duration, timedelta):
            hours, remainder = divmod(duration.total_seconds(), 3600)
            minutes = remainder // 60
            return f"{int(hours)}h {int(minutes)}m"
        return "N/A"
class PreFareOption(models.Model):
    flight = models.ForeignKey(PreFlight, on_delete=models.CASCADE, related_name='prefare_options')

    # Basic Info
    provider = models.CharField(max_length=100)  # e.g. "MakeMyTrip", "IndiGo"
    label = models.CharField(max_length=100)  # e.g. "SALE", "MMTSPECIAL", "SAVER"
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')

    # Baggage
    cabin_baggage_kg = models.IntegerField(default=7)
    checkin_baggage_kg = models.IntegerField(default=15)

    # Flexibility
    cancellation_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    date_change_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    free_date_change = models.BooleanField(default=False)

    # Food and more
    chargeable_seats = models.BooleanField(default=True)
    chargeable_meals = models.BooleanField(default=True)
    meals_info_available = models.BooleanField(default=False)

    # Benefits or Offers
    offer_description = models.CharField(max_length=255, blank=True, null=True)
    benefit_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.label} ({self.price} {self.currency}) for flight {self.flight}"


class Traveller(models.Model):
    TYPE_CHOICES = [("Adult", "Adult"), ("Child", "Child"), ("Infant", "Infant")]
    GENDER_CHOICES = [("Male", "Male"), ("Female", "Female")]

    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    gender = models.CharField(max_length=6, choices=GENDER_CHOICES)

    # Optional fields based on type
    phone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    dob = models.DateField(blank=True, null=True)


class BusFlight(models.Model):
    flight_number = models.CharField(max_length=10, unique=True)
    airline = models.CharField(max_length=100)
    departure_airport = models.ForeignKey(Airport, related_name='busdepartures', on_delete=models.CASCADE)
    arrival_airport = models.ForeignKey(Airport, related_name='busarrivals', on_delete=models.CASCADE)
    def __str__(self):
        return f"{self.flight_number} ({self.departure_airport} → {self.arrival_airport})"
class BusFareOption(models.Model):
    flight = models.ForeignKey(BusFlight, on_delete=models.CASCADE, related_name='busfare_options')

    # Basic Info
    provider = models.CharField(max_length=100)  # e.g. "MakeMyTrip", "IndiGo"
    label = models.CharField(max_length=100)  # e.g. "SALE", "MMTSPECIAL", "SAVER"
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')

    # Baggage
    cabin_baggage_kg = models.IntegerField(default=7)
    checkin_baggage_kg = models.IntegerField(default=15)

    # Flexibility
    cancellation_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    date_change_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    free_date_change = models.BooleanField(default=False)

    # Amenities
    chargeable_seats = models.BooleanField(default=True)
    chargeable_meals = models.BooleanField(default=True)
    meals_info_available = models.BooleanField(default=False)

    # Benefits or Offers
    offer_description = models.CharField(max_length=255, blank=True, null=True)
    benefit_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.label} ({self.price} {self.currency}) for flight {self.flight}"
class BusFlightDate(models.Model):
    flight = models.ForeignKey(BusFlight, related_name='busschedules', on_delete=models.CASCADE)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'),
        ('boarding', 'Boarding'),
        ('departed', 'Departed'),
        ('arrived', 'Arrived'),
        ('delayed', 'Delayed'),
        ('cancelled', 'Cancelled')
    ], default='scheduled')

    def __str__(self):
        return f"{self.flight.flight_number} - {self.departure_time.strftime('%Y-%m-%d %H:%M')}"

    def get_duration(self):
        duration = self.arrival_time - self.departure_time
        if isinstance(duration, timedelta):
            hours, remainder = divmod(duration.total_seconds(), 3600)
            minutes = remainder // 60
            return f"{int(hours)}h {int(minutes)}m"
        return "N/A"


class FirstFlight(models.Model):
    flight_number = models.CharField(max_length=10, unique=True)
    airline = models.CharField(max_length=100)
    departure_airport = models.ForeignKey(Airport, related_name='firstdepartures', on_delete=models.CASCADE)
    arrival_airport = models.ForeignKey(Airport, related_name='firstarrivals', on_delete=models.CASCADE)
    def __str__(self):
        return f"{self.flight_number} ({self.departure_airport} → {self.arrival_airport})"
class FirstFareOption(models.Model):
    flight = models.ForeignKey(FirstFlight, on_delete=models.CASCADE, related_name='firstfare_options')

    # Basic Info
    provider = models.CharField(max_length=100)  # e.g. "MakeMyTrip", "IndiGo"
    label = models.CharField(max_length=100)  # e.g. "SALE", "MMTSPECIAL", "SAVER"
    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default='INR')

    # Baggage
    cabin_baggage_kg = models.IntegerField(default=7)
    checkin_baggage_kg = models.IntegerField(default=15)

    # Flexibility
    cancellation_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    date_change_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    free_date_change = models.BooleanField(default=False)

    # Amenities
    chargeable_seats = models.BooleanField(default=True)
    chargeable_meals = models.BooleanField(default=True)
    meals_info_available = models.BooleanField(default=False)

    # Benefits or Offers
    offer_description = models.CharField(max_length=255, blank=True, null=True)
    benefit_value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.label} ({self.price} {self.currency}) for flight {self.flight}"
class FirstFlightDate(models.Model):
    flight = models.ForeignKey(FirstFlight, related_name='firstschedules', on_delete=models.CASCADE)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=[
        ('scheduled', 'Scheduled'),
        ('boarding', 'Boarding'),
        ('departed', 'Departed'),
        ('arrived', 'Arrived'),
        ('delayed', 'Delayed'),
        ('cancelled', 'Cancelled')
    ], default='scheduled')

    def __str__(self):
        return f"{self.flight.flight_number} - {self.departure_time.strftime('%Y-%m-%d %H:%M')}"

    def get_duration(self):
        duration = self.arrival_time - self.departure_time
        if isinstance(duration, timedelta):
            hours, remainder = divmod(duration.total_seconds(), 3600)
            minutes = remainder // 60
            return f"{int(hours)}h {int(minutes)}m"
        return "N/A"