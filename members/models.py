import random
import string
from django.db import models
from django.core.validators import RegexValidator
from django.utils.timezone import now
from django.core.exceptions import ValidationError
from settings.models import Community, ApostolicMovement  # Import ApostolicMovement

class ChurchMember(models.Model):
    """
    Model to represent a church member.
    """

    # Validators
    phone_validator = RegexValidator(
        regex=r'^255\d{9}$',  # Updated regex to start with 255
        message="Phone number must be in the format: 255XXXXXXXXX (9 digits after 255)."
    )
    email_validator = RegexValidator(
        regex=r'^[a-zA-Z0-9._%+-]+@gmail\.com$',
        message="Email must be a valid Gmail address and end with '@gmail.com'."
    )

    # Unique Member ID (Very Rough 20 Characters)
    member_id = models.CharField(
        max_length=20,
        unique=True,
        blank=True,
        null=True,
        help_text="Unique ID consisting of a highly randomized mix of 10 letters and 10 numbers."
    )

    # Status Field (Active/Inactive/Pending)
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
        ('Pending', 'Pending'),
    ]
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='Active',
        help_text="Indicates whether the church member is active, inactive, or pending."
    )

    # 📅 Date Created (Auto-filled)
    date_created = models.DateTimeField(
        default=now,
        editable=False,
        help_text="Date and time when the member was created."
    )

    # Terms and Conditions Agreement
    agreed_to_terms = models.BooleanField(
        default=False,
        help_text="Indicates whether the member has agreed to the terms and conditions."
    )

    # Basic Information
    full_name = models.CharField(max_length=255, help_text="Full name of the church member.")
    date_of_birth = models.DateField(help_text="Date of birth.")
    gender = models.CharField(
        max_length=10,
        choices=[('Male', 'Male'), ('Female', 'Female')],
        help_text="Gender of the church member."
    )
    phone_number = models.CharField(
        max_length=12,  # Updated length to 12 (255XXXXXXXXX)
        unique=True,
        validators=[phone_validator],
        help_text="Phone number in the format: 255XXXXXXXXX."
    )
    email = models.EmailField(
        blank=True,
        null=True,
        validators=[email_validator],
        help_text="Email address (must end with '@gmail.com')."
    )
    address = models.TextField(help_text="Full address of the church member.")

    # Community
    community = models.ForeignKey(
        Community,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
        help_text="The community (Jumuiya) this church member belongs to."
    )

    # Apostolic Movement
    apostolic_movement = models.ForeignKey(
        ApostolicMovement,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
        help_text="The apostolic movement this church member is part of."
    )
    is_the_member_a_leader_of_the_movement = models.BooleanField(
        default=False,
        help_text="Is the member a leader of the apostolic movement?"
    )

    # Baptism Fields
    is_baptised = models.BooleanField(default=False, help_text="Has the member been baptized?")
    date_of_baptism = models.DateField(blank=True, null=True, help_text="Date of baptism (if baptized).")
    baptism_certificate = models.FileField(
        upload_to='baptism_certificates/',
        blank=True,
        null=True,
        help_text="Upload baptism certificate or document."
    )

    # First Communion Fields
    has_received_first_communion = models.BooleanField(default=False, help_text="Has the member received First Communion?")
    date_of_communion = models.DateField(blank=True, null=True, help_text="Date of First Communion (if received).")
    communion_certificate = models.FileField(
        upload_to='communion_certificates/',
        blank=True,
        null=True,
        help_text="Upload First Communion certificate or document."
    )

    # Confirmation Fields
    is_confirmed = models.BooleanField(default=False, help_text="Has the member been confirmed?")
    date_confirmed = models.DateField(blank=True, null=True, help_text="Date of confirmation (if confirmed).")
    confirmation_certificate = models.FileField(
        upload_to='confirmation_certificates/',
        blank=True,
        null=True,
        help_text="Upload Confirmation certificate or document."
    )

    # Marriage Fields
    is_married = models.BooleanField(default=False, help_text="Is the member married?")
    marital_status = models.CharField(
        max_length=20,
        choices=[
            ('Single', 'Single'),
            ('Married', 'Married'),
            ('Divorced', 'Divorced'),
            ('Widowed', 'Widowed'),
        ],
        help_text="Marital status of the church member."
    )
    date_of_marriage = models.DateField(blank=True, null=True, help_text="Date of marriage (if married).")
    marriage_certificate = models.FileField(
        upload_to='marriage_certificates/',
        blank=True,
        null=True,
        help_text="Upload Marriage certificate or document."
    )

    # Other Information
    spouse_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Name of the person the member is married to (if applicable)."
    )
    number_of_children = models.CharField(
        max_length=10,
        blank=True,
        null=True,
        help_text="Number of children (if applicable)."
    )
    job = models.CharField(max_length=255, help_text="Job or profession of the member.")
    talent = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Talent of the member (if applicable)."
    )

    # 'services' field
    services = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Church services or ministries the member is involved in (e.g., Choir, Sunday School teacher)."
    )

    # Emergency Contact
    emergency_contact_name = models.CharField(
        max_length=255,
        help_text="Name of the person to contact during an emergency."
    )
    emergency_contact_phone = models.CharField(
        max_length=12,  # Updated length to 12 (255XXXXXXXXX)
        validators=[phone_validator],
        help_text="Phone number of the emergency contact (format: 255XXXXXXXXX)."
    )

    # Other Details
    disability = models.TextField(
        blank=True,
        null=True,
        help_text="Any disability the church member has (if applicable)."
    )
    special_interests = models.TextField(
        blank=True,
        null=True,
        help_text="Special interests of the church member (if applicable)."
    )
    passport = models.ImageField(
        upload_to='church_member_passports/',
        blank=True,
        null=True,
        help_text="Upload the passport photo of the member."
    )

    def __str__(self):
        return f"{self.full_name} ({self.phone_number}) - {self.status}"

    def generate_unique_member_id(self):
        """
        Generates a highly randomized unique 20-character member ID.
        - Mixes 10 random letters (A-Z) and 10 random numbers (0-9)
        - Completely shuffled for maximum randomness
        - Ensures uniqueness across all Church Members
        """
        while True:
            characters = list(
                ''.join(random.choices(string.ascii_uppercase, k=10)) +
                ''.join(random.choices(string.digits, k=10))
            )
            random.shuffle(characters)
            member_id = ''.join(characters)

            if not ChurchMember.objects.filter(member_id=member_id).exists():
                return member_id

    #
    # 🔸 Put all validations here in clean(), then call self.full_clean() in save().
    #
    def clean(self):
        super().clean()

        # ❌ A member cannot receive First Communion without being baptized
        if self.has_received_first_communion and not self.is_baptised:
            raise ValidationError("A member cannot receive First Communion without being baptized.")

        # ❌ A member cannot be confirmed without First Communion & Baptism
        if self.is_confirmed and (not self.has_received_first_communion or not self.is_baptised):
            raise ValidationError("A member cannot be confirmed without being baptized and receiving First Communion.")

        # ❌ A member cannot be married without Confirmation, First Communion, and Baptism
        if self.is_married and (not self.is_confirmed or not self.has_received_first_communion or not self.is_baptised):
            raise ValidationError("A married member must be baptized, have First Communion, and be confirmed.")

        # ❌ If marital status is "Married", the member should be married
        if self.marital_status == "Married" and not self.is_married:
            raise ValidationError("A member with 'Married' status must also be marked as married.")

    def save(self, *args, **kwargs):
        """
        Overrides the save method:
        - Calls full_clean() to ensure all model validations are respected.
        - Ensures the member_id is set if not existing yet.
        """
        self.full_clean()  # This calls clean() and ensures the validations run
        if not self.member_id:  # generate unique member_id if not set
            self.member_id = self.generate_unique_member_id()
        super().save(*args, **kwargs)
