# forms.py
from django import forms
from django.forms import formset_factory
from datetime import date

TRIP_CHOICES = [
    ('one_way', 'One Way'),
    ('round_trip', 'Round Trip'),
    ('multi_city', 'Multi City'),
]

FARE_TYPES = [
    ('regular', 'Regular'),
    ('student', 'Student'),
    ('senior', 'Senior Citizen'),
    ('armed', 'Armed Forces'),
    ('doctor', 'Doctor and Nurses'),
]

CLASS_CHOICES = [
    ('Economy/Premium Economy', 'Economy/Premium Economy'),
    ('Premium Economy', 'Premium Economy'),
    ('Business', 'Business'),
    ('First Class', 'First Class'),
]


class FlightSearchForm(forms.Form):
    trip_type = forms.ChoiceField(choices=TRIP_CHOICES, widget=forms.RadioSelect, initial='multi_city')

    from_city_1 = forms.CharField(required=False)
    to_city_1 = forms.CharField(required=False)
    depart_1 = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date', 'min': date.today()}))
    return_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    adults = forms.IntegerField(min_value=1, initial=1)
    children = forms.IntegerField(min_value=0, initial=0)
    infants = forms.IntegerField(min_value=0, initial=0)
    travel_class = forms.ChoiceField(choices=CLASS_CHOICES)
    fare_type = forms.ChoiceField(choices=FARE_TYPES, widget=forms.RadioSelect)


class MultiCitySegmentForm(forms.Form):
    from_city = forms.CharField()
    to_city = forms.CharField()
    depart = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))


MultiCityFormSet = formset_factory(MultiCitySegmentForm, extra=0)
