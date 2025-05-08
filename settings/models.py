from django.db import models
from django.core.exceptions import ValidationError
from django.utils.timezone import now  # Importing timezone for automatic timestamp

class Year(models.Model):
    """
    Model to represent a year with a 'current' flag.
    Ensures only one year can be set to current at a time.
    Also ensures at least one year must be set as current.
    """

    YEAR_CHOICES = [(year, str(year)) for year in range(2020, 2081)]  # Updated range

    year = models.IntegerField(choices=YEAR_CHOICES, unique=True, help_text="Select a year from 2020 to 2080.")
    is_current = models.BooleanField(default=False, help_text="Set this year as the current year.")
    date_created = models.DateTimeField(default=now, help_text="Timestamp when the year was added.")

    def clean(self):
        """
        Custom validation:
        - Prevent setting future years as current.
        - Ensure at least one year is always set as current.
        """
        current_system_year = now().year  # Get the actual current year from the system

        if self.is_current and self.year > current_system_year:
            raise ValidationError(f"You cannot set {self.year} as the current year. The actual current year is {current_system_year}.")

        if not self.is_current:
            # Ensure at least one year remains current
            if not Year.objects.exclude(pk=self.pk).filter(is_current=True).exists():
                raise ValidationError("At least one year must be set as the current year.")

    def save(self, *args, **kwargs):
        self.clean()  # Run validation before saving

        if self.is_current:
            # If this year is set to current, set all other years to not current
            Year.objects.update(is_current=False)

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """
        Prevent deletion of the only current year.
        """
        if self.is_current:
            # Ensure another year exists as current before deleting
            if not Year.objects.exclude(pk=self.pk).filter(is_current=True).exists():
                raise ValidationError("You cannot delete the only current year. Set another year as current first.")

        super().delete(*args, **kwargs)

    def __str__(self):
        return f"{self.year} ({'Current' if self.is_current else 'Not Current'})"

import random
from django.db import models
from django.utils.timezone import now

class Zone(models.Model):
    """
    Model to represent church zones (Kanda).
    """

    zone_id = models.PositiveIntegerField(unique=True, blank=True, null=True, help_text="Randomly generated 6-digit ID for the zone.")
    name = models.CharField(max_length=255, unique=True, help_text="Name of the zone (Kanda).")
    description = models.TextField(blank=True, null=True, help_text="Short description of the zone.")
    location = models.CharField(max_length=255, help_text="Physical location of the zone.")

    date_created = models.DateTimeField(default=now, help_text="Timestamp when the zone was created.")
    date_updated = models.DateTimeField(auto_now=True, help_text="Timestamp when the zone was last updated.")

    class Meta:
        ordering = ['name']  # Order zones alphabetically

    def __str__(self):
        return f"{self.name} - {self.location}"

    def generate_unique_zone_id(self):
        """
        Generates a unique 6-digit ID for the zone.
        Ensures the ID is not already used.
        """
        while True:
            random_id = random.randint(100000, 999999)  # Generate a 6-digit number
            if not Zone.objects.filter(zone_id=random_id).exists():
                return random_id

    def save(self, *args, **kwargs):
        """
        Overrides the save method to ensure the unique zone_id is set before saving.
        """
        if not self.zone_id:  # Only generate if not already set
            self.zone_id = self.generate_unique_zone_id()
        super().save(*args, **kwargs)

from django.db import models
from django.utils.timezone import now
from .models import Zone  # Ensure Zone is imported
import random

class Community(models.Model):
    """
    Model to represent communities (Jumuiya) within a zone (Kanda).
    """
    community_id = models.PositiveIntegerField(
        unique=True, blank=True, null=True, help_text="7-digit unique Community ID"
    )
    name = models.CharField(max_length=255, unique=True, help_text="Name of the community (Jumuiya).")
    zone = models.ForeignKey(Zone, on_delete=models.CASCADE, related_name="communities", help_text="Zone this community belongs to.")
    description = models.TextField(blank=True, null=True, help_text="Brief description of the community.")
    location = models.CharField(max_length=255, help_text="Physical location of the community.")
    date_created = models.DateTimeField(default=now, help_text="Timestamp when the community was created.")
    date_updated = models.DateTimeField(auto_now=True, help_text="Timestamp when the community was last updated.")

    class Meta:
        ordering = ['name']  # Order communities alphabetically

    def save(self, *args, **kwargs):
        """ Automatically generate a unique 7-digit community_id if not set """
        if not self.community_id:
            while True:
                new_id = random.randint(1000000, 9999999)  # Generate 7-digit ID
                if not Community.objects.filter(community_id=new_id).exists():
                    self.community_id = new_id
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.zone.name})"


import requests
from django.db import models
from django.core.exceptions import ValidationError

class ChurchLocation(models.Model):
    latitude = models.FloatField(help_text="Latitude coordinate of the church")
    longitude = models.FloatField(help_text="Longitude coordinate of the church")
    altitude = models.FloatField(blank=True, null=True, help_text="Altitude (optional, will be auto-calculated if left blank)")
    is_active = models.BooleanField(default=False, help_text="Mark this location as the active church location")

    def fetch_altitude(self):
        """
        Fetch the altitude for the given latitude and longitude using Open-Elevation API.
        """
        try:
            api_url = f"https://api.open-elevation.com/api/v1/lookup?locations={self.latitude},{self.longitude}"
            response = requests.get(api_url)
            if response.status_code == 200:
                data = response.json()
                altitude_value = data.get("results", [{}])[0].get("elevation", None)
                return altitude_value
            return None
        except Exception as e:
            print(f"⚠️ Error fetching altitude: {e}")
            return None

    def clean(self):
        """
        Prevents more than one ChurchLocation from being created.
        """
        if not self.pk and ChurchLocation.objects.exists():
            raise ValidationError("Only one ChurchLocation is allowed. Update the existing one instead.")

    def save(self, *args, **kwargs):
        """
        Ensures only one ChurchLocation exists at a time.
        If a new one is attempted, it raises an error.
        """
        if not self.pk and ChurchLocation.objects.exists():
            raise ValidationError("Only one ChurchLocation is allowed. Please update the existing one.")

        if not self.altitude:
            self.altitude = self.fetch_altitude()

        if self.is_active:
            # Ensure only one location is active
            ChurchLocation.objects.exclude(pk=self.pk).update(is_active=False)

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """
        Allows deleting the only location, which will then allow a new one to be created.
        """
        super().delete(*args, **kwargs)

    def __str__(self):
        return f"Church Location: ({self.latitude}, {self.longitude}, {self.altitude}) {'[Active]' if self.is_active else ''}"


from django.db import models
from django.utils.timezone import now

class ApostolicMovement(models.Model):
    """
    Model representing different apostolic movements such as prayer groups,
    charity organizations, evangelization groups, and more.
    """

    # Choices for movement type
    MOVEMENT_TYPES = [
        ('prayer_group', 'Prayer Group'),
        ('charity_organization', 'Charity Organization'),
        ('evangelization_group', 'Evangelization Group'),
        ('youth_organization', 'Youth Organization'),
        ('womens_group', "Women's Group"),
        ('mens_group', "Men's Group"),
        ('others', 'Others'),
    ]

    name = models.CharField(max_length=255, unique=True, help_text="Name of the Apostolic Movement.")
    movement_type = models.CharField(max_length=50, choices=MOVEMENT_TYPES, help_text="Type of Apostolic Movement.")
    description = models.TextField(blank=True, null=True, help_text="Detailed explanation of the Apostolic Movement.")
    established_date = models.DateField(help_text="Date when the movement was established.")
    date_created = models.DateTimeField(default=now, help_text="Timestamp when the movement was added.")
    date_updated = models.DateTimeField(auto_now=True, help_text="Timestamp when the movement was last updated.")

    class Meta:
        ordering = ['name']  # Default ordering by name

    def __str__(self):
        return f"{self.name} ({self.get_movement_type_display()})"
