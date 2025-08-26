from django import forms
from .models import Booking
from datetime import date

# 🔥 Your predefined list of locations
LOCATION_CHOICES = [
    ('ahmedabad', 'Ahmedabad'),
    ('dwarka','Dwarka'),
    ('amritsar', 'Amritsar'),
    ('bengaluru', 'Bengaluru'),
    ('bhopal', 'Bhopal'),
    ('bhubaneswar', 'Bhubaneswar'),
    ('chandigarh', 'Chandigarh'),
    ('chennai', 'Chennai'),
    ('coimbatore', 'Coimbatore'),
    ('delhi', 'Delhi'),
    ('dehradun', 'Dehradun'),
    ('faridabad', 'Faridabad'),
    ('ghaziabad', 'Ghaziabad'),
    ('goa', 'Goa'),
    ('gurgaon', 'Gurgaon'),
    ('guwahati', 'Guwahati'),
    ('hyderabad', 'Hyderabad'),
    ('indore', 'Indore'),
    ('jaipur', 'Jaipur'),
    ('jalandhar', 'Jalandhar'),
    ('jammu', 'Jammu'),
    ('jamshedpur', 'Jamshedpur'),
    ('kanpur', 'Kanpur'),
    ('kochi', 'Kochi'),
    ('kolkata', 'Kolkata'),
    ('lucknow', 'Lucknow'),
    ('ludhiana', 'Ludhiana'),
    ('mangalore', 'Mangalore'),
    ('mumbai', 'Mumbai'),
    ('mysore', 'Mysore'),
    ('nagpur', 'Nagpur'),
    ('nashik', 'Nashik'),
    ('noida', 'Noida'),
    ('patna', 'Patna'),
    ('pondicherry', 'Pondicherry'),
    ('pune', 'Pune'),
    ('raipur', 'Raipur'),
    ('rajkot', 'Rajkot'),
    ('ranchi', 'Ranchi'),
    ('shimla', 'Shimla'),
    ('srinagar', 'Srinagar'),
    ('surat', 'Surat'),
    ('thiruvananthapuram', 'Thiruvananthapuram'),
    ('tirupati', 'Tirupati'),
    ('udaipur', 'Udaipur'),
    ('varanasi', 'Varanasi'),
    ('vijayawada', 'Vijayawada'),
    ('visakhapatnam', 'Visakhapatnam'),

]
ROOM_CHOICES = [(i, f"{i} Room{'s' if i > 1 else ''}") for i in range(1, 11)]
GUEST_CHOICES = [(i, f"{i} Guest{'s' if i > 1 else ''}") for i in range(1, 51)]

class BookingForm(forms.ModelForm):
    location = forms.ChoiceField(
        choices=LOCATION_CHOICES,
        widget=forms.Select(attrs={'class': 'location-select'})
    )

    guests = forms.ChoiceField(
        choices=GUEST_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Booking
        fields = ['location', 'check_in', 'check_out', 'guests']
        widgets = {
            'check_in': forms.DateInput(attrs={'type': 'date', 'min': date.today().isoformat()}),
            'check_out': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')
        today = date.today()

        if check_in and check_in < today:
            self.add_error('check_in', "Check-in cannot be in the past.")
        if check_out and check_out <= check_in:
            self.add_error('check_out', "Check-out must be after check-in.")
