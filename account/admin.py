from django.contrib import admin # type: ignore
from django.contrib.auth.admin import UserAdmin # type: ignore
from account.models import User


class UserModelAdmin(UserAdmin):
    model = User
    list_display = ["id", "email", "name", "is_active",
                    "is_superuser", "is_staff", "is_customer", "is_seller"]
    list_filter = ["is_superuser"]
    fieldsets = [
        ("User Credentials", {"fields": ["email", "password"]}),
        ("Personal Information", {"fields": ["name", "city"]}),
        ("Permissions", {"fields": [
         "is_active", "is_staff", "is_superuser", "is_customer", "is_seller"]})
    ]
    # add_fieldsets is not a standard ModelAdmin attribute. UserModelAdmin
    # overrides get_fieldsets to use this attribute when creating a user.
    # add_fieldsets is a list of tuples. Each tuple represents a section in the Add User form.
    add_fieldsets = [
        (
            #  It is the title of the section. Setting this to None leaves the section title blank.
            None,
            {
                # Its a css class to make full width admin layout
                "classes": ["wide"],
                # This fields will appear in admin panel add user form
                "fields": ["email", "password1", "password2"],
            },
        ),
    ]

    search_fields = ["email"]
    ordering = ["email", "id"]
    filter_horizontal = []


# Now register the new UserModelAdmin
admin.site.register(User, UserModelAdmin)
