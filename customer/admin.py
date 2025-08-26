from django.contrib import admin
from .models import *

# admin.site.register(Booking)
# admin.site.register(Hotel)
# admin.site.register(Hotel_room)
# admin.site.register(Room)
# admin.site.register(HotelInfo)
# admin.site.register(Hotel_detail)
# admin.site.register(RoomFacility)
# admin.site.register(GuestReview)

# class HotelThumbnailInline(admin.TabularInline):
#     model = HotelThumbnail
#     extra = 4  # show 4 image inputs by default

# class HotelInfoAdmin(admin.ModelAdmin):
#     inlines = [HotelThumbnailInline]




admin.site.register(HotelDetails)
admin.site.register(HotelPhoto)
admin.site.register(RoomDetails)
admin.site.register(RoomPhoto)
admin.site.register(Policy)
admin.site.register(HotelFacility)
admin.site.register(Review)
admin.site.register(GuestBooking)
admin.site.register(GuestInfo)

