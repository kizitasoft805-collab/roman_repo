from django.db import models
from django.utils.timezone import now
from members.models import ChurchMember
from settings.models import Year  # Import the Year model

class Offerings(models.Model):
    """
    Model to manage all church offerings.
    """

    # Choices for Service Time
    SERVICE_TIME_CHOICES = [
        ('Morning', 'Morning'),
        ('Afternoon', 'Afternoon'),
        ('Evening', 'Evening'),
        ('Night', 'Night'),
    ]

    # 📅 Year (Automatically Set to the Current Year)
    year = models.ForeignKey(
        Year, on_delete=models.PROTECT, null=True, blank=True,
        related_name="offerings", help_text="The year in which this offering was recorded."
    )

    # 📅 Date Given (Default: Today)
    date_given = models.DateField(
        default=now,
        help_text="The date offering was given. Displays the day of the week."
    )

    # ⏰ Service Time
    service_time = models.CharField(
        max_length=10,
        choices=SERVICE_TIME_CHOICES,
        help_text="The service during which the offering was collected."
    )

    # 💰 Amount Collected
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Total amount of money collected."
    )

    # 👤 Collected By (Church Member)
    collected_by = models.ForeignKey(
        ChurchMember,
        on_delete=models.SET_NULL,
        null=True,
        related_name="offerings_collected",
        help_text="The church member who collected the offering."
    )

    # 📝 Recorded By (Church Member)
    recorded_by = models.ForeignKey(
        ChurchMember,
        on_delete=models.SET_NULL,
        null=True,
        related_name="offerings_recorded",
        help_text="The church member who recorded the offering."
    )

    # 📖 Mass Name
    mass_name = models.CharField(
        max_length=255,
        help_text="The name of the mass during which the offering was collected."
    )

    # 🗒️ Notes
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional details or notes about this offering."
    )

    # ⏳ Date Created (Auto Now)
    date_created = models.DateTimeField(
        auto_now_add=True,
        help_text="The date and time when this offering was recorded."
    )

    # 🕒 Date Updated (Auto Now)
    date_updated = models.DateTimeField(
        auto_now=True,
        help_text="The date and time when this offering was last updated."
    )

    def save(self, *args, **kwargs):
        """
        Ensure that the offering is assigned to the current year automatically.
        """
        if not self.year:
            current_year = Year.objects.filter(is_current=True).first()
            if current_year:
                self.year = current_year
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.mass_name} - {self.date_given.strftime('%A, %d %B %Y')} - {self.service_time} - {self.amount} TZS"


import random
import string
from datetime import datetime
from django.db import models
from django.utils.timezone import now
from members.models import ChurchMember
from settings.models import Year  # Import the Year model

class Tithe(models.Model):
    """
    Model to store information about tithes in the Catholic Church.
    """

    # 🔗 Member Relationship
    member = models.ForeignKey(
        ChurchMember,
        on_delete=models.CASCADE,
        related_name='tithes',
        help_text="The member who gave the tithe."
    )

    # 💰 Amount in TZS
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="The amount of tithe given in Tanzanian Shillings (TZS)."
    )

    # 💳 Payment Method Choices
    PAYMENT_METHOD_CHOICES = [
        ('Cash', 'Cash'),
        ('Mobile Payment', 'Mobile Payment'),
        ('Bank Transfer', 'Bank Transfer'),
        ('Cheque', 'Cheque'),
        ('Others', 'Others'),
    ]
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default='Cash',
        help_text="Method of payment for the tithe."
    )

    # 📅 Date Given (default is current date)
    date_given = models.DateField(
        default=now,
        help_text="Date when the tithe was given. Can be updated if needed."
    )

    # 🎯 Purpose of the Tithe
    purpose = models.TextField(
        blank=True,
        null=True,
        help_text="Purpose for which the tithe was given."
    )

    # 🧾 Receipt Number (Automatically Generated)
    receipt_number = models.CharField(
        max_length=10,
        unique=True,
        editable=False,
        help_text="Automatically generated receipt number (5 numbers + 5 uppercase letters)."
    )

    # 📆 Year (Automatically assigned to the current year)
    year = models.ForeignKey(
        Year,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tithes',
        help_text="The year this tithe belongs to. Automatically set to the current year."
    )

    # 📅 Date Created
    date_created = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the tithe was recorded."
    )

    # 📅 Date Updated
    date_updated = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the tithe was last updated."
    )

    def __str__(self):
        return f"Tithe from {self.member.full_name} - {self.amount} TZS"

    def generate_receipt_number(self):
        """
        Generates a random 10-character receipt number:
        - 5 random digits (1-9)
        - 5 random uppercase letters (A-Z)
        - Shuffled to ensure randomness
        """
        digits = ''.join(random.choices('123456789', k=5))
        letters = ''.join(random.choices(string.ascii_uppercase, k=5))
        combined = list(digits + letters)
        random.shuffle(combined)
        receipt_number = ''.join(combined)

        # Ensure uniqueness
        while Tithe.objects.filter(receipt_number=receipt_number).exists():
            random.shuffle(combined)
            receipt_number = ''.join(combined)

        return receipt_number

    def save(self, *args, **kwargs):
        """
        Overrides the save method to:
        - Generate a unique receipt number when creating a new tithe.
        - Assign the current year automatically.
        """
        # ✅ Assign the current year if not already set
        if not self.year:
            try:
                current_year = Year.objects.get(is_current=True)
                self.year = current_year
            except Year.DoesNotExist:
                raise ValueError("No current year is set. Please set a current year in the system.")

        # ✅ Generate receipt number if not set
        if not self.receipt_number:
            self.receipt_number = self.generate_receipt_number()

        super().save(*args, **kwargs)

    def time_since_given(self):
        """
        Calculates the time since the tithe was given.
        Displays the difference in seconds, minutes, hours, days, weeks, months, or years.
        Works for both past and future dates.
        """
        now_date = now().date()
        delta = now_date - self.date_given
        days_difference = delta.days
        seconds_difference = abs(delta.total_seconds())

        if seconds_difference < 60:
            return f"{int(seconds_difference)} seconds {'ago' if days_difference >= 0 else 'from now'}"
        elif seconds_difference < 3600:
            return f"{int(seconds_difference // 60)} minutes {'ago' if days_difference >= 0 else 'from now'}"
        elif seconds_difference < 86400:
            return f"{int(seconds_difference // 3600)} hours {'ago' if days_difference >= 0 else 'from now'}"
        elif abs(days_difference) < 7:
            return f"{abs(days_difference)} days {'ago' if days_difference >= 0 else 'from now'}"
        elif abs(days_difference) < 30:
            return f"{abs(days_difference // 7)} weeks {'ago' if days_difference >= 0 else 'from now'}"
        elif abs(days_difference) < 365:
            return f"{abs(days_difference // 30)} months {'ago' if days_difference >= 0 else 'from now'}"
        else:
            return f"{abs(days_difference // 365)} years {'ago' if days_difference >= 0 else 'from now'}"

    class Meta:
        ordering = ['-date_given']

import random
import string
from datetime import timedelta
from django.db import models
from django.utils.timezone import now
from django.core.validators import MinValueValidator
from properties.models import ChurchAsset
from settings.models import Year


class FacilityRenting(models.Model):
    """
    Model to store facility renting details for church assets.
    """

    # 📅 Year ForeignKey
    year = models.ForeignKey(
        Year,
        on_delete=models.PROTECT,
        related_name='facility_rentings',
        help_text="The year this renting belongs to."
    )

    # 🔗 ForeignKey to ChurchAsset
    property_rented = models.ForeignKey(
        ChurchAsset,
        on_delete=models.CASCADE,
        related_name='facility_rentings',
        help_text="The church asset that is being rented."
    )

    # 👤 Name of the Rentor
    rentor_name = models.CharField(
        max_length=255,
        help_text="Name of the person renting the asset."
    )

    # 💰 Amount in TZS
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Rental amount in Tanzanian Shillings (TZS)"
    )

    # 📅 Date Rented
    date_rented = models.DateField(
        default=now,
        help_text="Date when the asset was rented."
    )

    # 📅 End Date (New Field)
    end_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date when the rental period ends."
    )

    # 🎯 Purpose of Renting
    purpose = models.TextField(
        blank=True,
        null=True,
        help_text="Purpose for renting the facility."
    )

    # 🧾 Receipt ID (Automatically Generated)
    receipt_id = models.CharField(
        max_length=10,
        unique=True,
        editable=False,
        help_text="Automatically generated receipt ID (5 numbers + 5 uppercase letters)."
    )

    # 📅 Date Created (Auto-filled)
    date_created = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the renting record was created."
    )

    # 📅 Date Updated (Auto-updated)
    date_updated = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the renting record was last updated."
    )

    def __str__(self):
        return f"Renting: {self.property_rented.name} by {self.rentor_name} - TZS {self.amount:,.2f}"

    def generate_receipt_id(self):
        """
        Generates a unique 10-character receipt ID:
        - 5 random digits (1-9)
        - 5 random uppercase letters (A-Z)
        - Shuffled to ensure randomness
        """
        while True:
            digits = ''.join(random.choices('123456789', k=5))
            letters = ''.join(random.choices(string.ascii_uppercase, k=5))
            combined = list(digits + letters)
            random.shuffle(combined)
            receipt_id = ''.join(combined)

            if not FacilityRenting.objects.filter(receipt_id=receipt_id).exists():
                return receipt_id

    def rental_duration(self):
        """
        Calculates the duration between the date_rented and end_date.
        Returns duration in a human-readable format.
        """
        if self.end_date:
            delta = self.end_date - self.date_rented
            total_seconds = delta.total_seconds()

            if total_seconds < 60:
                return f"{int(total_seconds)} seconds"
            elif total_seconds < 3600:
                return f"{int(total_seconds // 60)} minutes"
            elif total_seconds < 86400:
                return f"{int(total_seconds // 3600)} hours"
            elif total_seconds < 604800:
                return f"{int(total_seconds // 86400)} days"
            elif total_seconds < 2592000:
                return f"{int(total_seconds // 604800)} weeks"
            elif total_seconds < 31536000:
                return f"{int(total_seconds // 2592000)} months"
            else:
                return f"{int(total_seconds // 31536000)} years"
        return "N/A"

    def save(self, *args, **kwargs):
        """
        Overrides the save method to:
        - Automatically generate a unique receipt ID when creating a new renting record
        - Set the current year if not provided
        """
        if not self.receipt_id:
            self.receipt_id = self.generate_receipt_id()

        # Set the current year if not already set
        if not self.year_id:
            try:
                current_year = Year.objects.get(is_current=True)
                self.year = current_year
            except Year.DoesNotExist:
                raise ValueError("No current year is set in the system.")

        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-date_rented']
        verbose_name = "Facility Renting"
        verbose_name_plural = "Facility Rentings"


from django.db import models
from django.utils.timezone import now

class SpecialContribution(models.Model):
    """
    Model to store special contribution details for church finances.
    """

    # 📝 Name of the Special Contribution
    name = models.CharField(
        max_length=255,
        unique=True,
        help_text="The name of the special contribution (e.g., Church Renovation Fund, Charity Drive, etc.)."
    )

    # 📋 Description of the Contribution
    description = models.TextField(
        blank=True,
        null=True,
        help_text="A brief description of the purpose or details of the special contribution."
    )

    # 📅 Date Created (Auto-filled)
    date_created = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the special contribution record was created."
    )

    # 📅 Date Updated (Auto-updated)
    date_updated = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the special contribution record was last updated."
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-date_created']
        verbose_name = "Special Contribution"
        verbose_name_plural = "Special Contributions"

from django.db import models
from django.utils.timezone import now
from settings.models import Year
from finance.models import SpecialContribution

class DonationItemFund(models.Model):
    """
    Model to store donation item fund details linked to a special contribution and year.
    """

    # 🔗 ForeignKey to SpecialContribution
    contribution_type = models.ForeignKey(
        SpecialContribution,
        on_delete=models.CASCADE,
        related_name='donation_item_funds',
        help_text="The special contribution this donation item fund belongs to."
    )

    # 📅 ForeignKey to Year (Automatically set to the current year)
    year = models.ForeignKey(
        Year,
        on_delete=models.PROTECT,
        related_name='donation_item_funds',
        help_text="The year this donation item fund belongs to."
    )

    # 📆 Period of the Donation
    period = models.CharField(
        max_length=100,
        help_text="The period associated with this donation (e.g., Q1 2024, January 2024, etc.)."
    )

    # ⛪ Mass Name
    mass_name = models.CharField(
        max_length=255,
        help_text="The name of the mass or event where this donation was made."
    )

    # 💰 Amount Obtained (NEW FIELD)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="The amount obtained from this donation."
    )

    # 📝 Notes
    notes = models.TextField(
        blank=True,
        null=True,
        help_text="Additional notes or remarks related to the donation."
    )

    # 📅 Date Created
    date_created = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the donation item fund was created."
    )

    # 📅 Date Updated
    date_updated = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the donation item fund was last updated."
    )

    def save(self, *args, **kwargs):
        """
        Automatically assign the current year if not provided.
        """
        if not self.year_id:
            try:
                current_year = Year.objects.get(is_current=True)
                self.year = current_year
            except Year.DoesNotExist:
                raise ValueError("No current year is set in the system.")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.mass_name} - {self.period} ({self.contribution_type.name})"

    class Meta:
        ordering = ['-date_created']
        verbose_name = "Donation Item Fund"
        verbose_name_plural = "Donation Item Funds"
