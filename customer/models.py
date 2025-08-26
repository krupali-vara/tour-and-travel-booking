from django.db import models
from django.core.validators import MinValueValidator
from datetime import date
from django.core.exceptions import ValidationError
from django.db import models
from account.models import *

class Booking(models.Model):
    location = models.CharField(max_length=100)
    check_in = models.DateField()
    check_out = models.DateField()
    rooms = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    guests = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.location} ({self.check_in} to {self.check_out})"
def clean(self):
    if self.check_in and self.check_out:
        if self.check_in < date.today():
            raise ValidationError("Check-in date cannot be in the past.")
        if self.check_out <= self.check_in:
            raise ValidationError("Check-out must be after check-in.")
class HotelDetails(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    area = models.CharField(max_length=100)  # e.g., Satellite, Bopal
    city = models.CharField(max_length=100)  # e.g., Ahmedabad
    address = models.CharField(max_length=255)
    map_link = models.URLField()

    def __str__(self):
        return self.nam
class HotelPhoto(models.Model):
    hotel = models.ForeignKey(HotelDetails, on_delete=models.CASCADE,related_name='hotelphotos')
    image = models.ImageField(upload_to='hotel_photos/')
    caption = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Photo for {self.hotel.name}"
class RoomDetails(models.Model):
    hotel = models.ForeignKey(HotelDetails, on_delete=models.CASCADE,related_name="rooms",null=True)
    room_type = models.CharField(max_length=100)  # e.g., Deluxe, Suite
    price = models.DecimalField(max_digits=10, decimal_places=2)
    capacity = models.PositiveIntegerField()
    bathroom_amenities = models.TextField(blank=True, help_text="e.g., Shower, Towels, Hair dryer")
    bedroom_amenities = models.TextField(blank=True, help_text="e.g., Bed linen, Wardrobe")
    entertainment_amenities = models.TextField(blank=True, help_text="e.g., TV, Cable channels")
    food_drink_amenities = models.TextField(blank=True, help_text="e.g., Minibar, Electric kettle")
    internet_amenities = models.TextField(blank=True, help_text="e.g., Free WiFi")
    other_amenities = models.TextField(blank=True, help_text="e.g., Air conditioning, Heating")
    def __str__(self):
        return f"{self.room_type}"
class RoomPhoto(models.Model):
    room = models.ForeignKey(RoomDetails, on_delete=models.CASCADE)
    image = models.ImageField(upload_to='room_photos/')
    caption = models.CharField(max_length=255, blank=True)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Photo for {self.room}"
class Policy(models.Model):
    hotel = models.ForeignKey(HotelDetails, on_delete=models.CASCADE)
    cancellation_policy = models.TextField()
    check_in_time = models.TimeField()
    check_out_time = models.TimeField()
    other_policies = models.TextField(blank=True)

    def __str__(self):
        return f"Policy {self.id}"
class HotelFacility(models.Model):
    hotel = models.ForeignKey(HotelDetails, on_delete=models.CASCADE)
    bathroom = models.TextField(blank=True, null=True, help_text="e.g., Shower, Towels")
    bedroom = models.TextField(blank=True, null=True, help_text="e.g., Bed linen, Wardrobe")
    kitchen = models.TextField(blank=True, null=True, help_text="e.g., Refrigerator, Electric kettle")
    living_area = models.TextField(blank=True, null=True, help_text="e.g., Sofa, Seating area")
    media_and_technology = models.TextField(blank=True, null=True, help_text="e.g., Flat-screen TV, Cable channels")
    internet = models.TextField(blank=True, null=True, help_text="e.g., Free WiFi")
    parking = models.TextField(blank=True, null=True, help_text="e.g., Free private parking")
    services = models.TextField(blank=True, null=True, help_text="e.g., Room service, Daily housekeeping")
    safety = models.TextField(blank=True, null=True, help_text="e.g., Fire extinguishers, Safe")
    general = models.TextField(blank=True, null=True, help_text="e.g., Air conditioning, Heating")

    def __str__(self):
        return f"Facility #{self.id}"
class Review(models.Model):
    hotel = models.ForeignKey(HotelDetails, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, related_name='hotel_reviews', on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField()  # e.g., 1 to 5 stars
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name} - {self.hotel.name} ({self.rating}⭐)"
class GuestInfo(models.Model):
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone_number = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.full_name} ({self.email})"
class GuestBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    hotel = models.ForeignKey(HotelDetails, on_delete=models.CASCADE)
    room = models.ForeignKey(RoomDetails, on_delete=models.CASCADE)
    guest  = models.ForeignKey(GuestInfo, on_delete=models.CASCADE,null=True)
    check_in = models.DateField()
    check_out = models.DateField()
    adults = models.PositiveIntegerField(default=1)
    children = models.PositiveIntegerField(default=0)
    rooms_booked = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.name} - {self.hotel.name} - {self.check_in}"
    




    
