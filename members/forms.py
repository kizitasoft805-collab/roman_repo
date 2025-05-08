from django import forms
from settings.models import Community, ApostolicMovement  # Import ApostolicMovement
from .models import ChurchMember
from django.forms import formset_factory

class ChurchMemberForm(forms.ModelForm):
    class Meta:
        model = ChurchMember
        exclude = ['passport', 'member_id']  # 'member_id' auto-generated, no need to display

        widgets = {
            # 🏷 Full Name
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '👤 Enter Full Name',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 🎂 Date of Birth
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # ⚥ Gender
            'gender': forms.Select(attrs={
                'class': 'form-control',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 📞 Phone Number
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '📞 255XXXXXXXXX',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 📧 Email
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': '📧 Enter Gmail Address',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 🏠 Address
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '🏠 Enter Full Address',
                'rows': 2,
                'style': 'border-radius: 15px; padding: 10px;',
            }),

            # 🌍 Community (Jumuiya)
            'community': forms.Select(attrs={
                'class': 'form-control',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 🔵 Status (Active/Inactive)
            'status': forms.Select(attrs={
                'class': 'form-control',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 🌊 Baptism Fields
            'is_baptised': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'style': 'width: 20px; height: 20px;',  # Slightly bigger for iPhone-like look
            }),
            'date_of_baptism': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'baptism_certificate': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'style': 'border-radius: 15px; padding: 10px;',
            }),

            # 🍞 First Communion Fields
            'has_received_first_communion': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'style': 'width: 20px; height: 20px;',
            }),
            'date_of_communion': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'communion_certificate': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'style': 'border-radius: 15px; padding: 10px;',
            }),

            # 🕊️ Confirmation Fields
            'is_confirmed': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'style': 'width: 20px; height: 20px;',
            }),
            'date_confirmed': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'confirmation_certificate': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'style': 'border-radius: 15px; padding: 10px;',
            }),

            # 💍 Marriage Fields
            'is_married': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'style': 'width: 20px; height: 20px;',
            }),
            'marital_status': forms.Select(attrs={
                'class': 'form-control',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'date_of_marriage': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'marriage_certificate': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'style': 'border-radius: 15px; padding: 10px;',
            }),

            # ❤️ Spouse
            'spouse_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '❤️ Enter Spouse Name (if applicable)',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'number_of_children': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '👶 Number of Children',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'job': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '💼 Enter Job or Profession',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'talent': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '🎨 Enter Talent (if applicable)',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 🛐 Services
            'services': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '🛐 Enter Services or Ministries (e.g., Choir)',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 🚨 Emergency Contact
            'emergency_contact_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '📛 Emergency Contact Name',
                'style': 'border-radius: 50px; padding: 10px;',
            }),
            'emergency_contact_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '📞 255XXXXXXXXX',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # ♿ Disability
            'disability': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '♿ Any Disability (if applicable)',
                'rows': 2,
                'style': 'border-radius: 15px; padding: 10px;',
            }),

            # 🌟 Special Interests
            'special_interests': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '🌟 Special Interests (if applicable)',
                'rows': 2,
                'style': 'border-radius: 15px; padding: 10px;',
            }),

            # 🕊️ Apostolic Movement
            'apostolic_movement': forms.Select(attrs={
                'class': 'form-control',
                'style': 'border-radius: 50px; padding: 10px;',
            }),

            # 👑 Is the Member a Leader of the Movement?
            'is_the_member_a_leader_of_the_movement': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'style': 'width: 20px; height: 20px;',
            }),
        }

        labels = {
            'date_of_birth': '🎂 Date of Birth',
            'gender': '⚥ Gender',
            'community': '🌍 Community (Jumuiya)',
            'status': '🔵 Status',
            'is_baptised': '🌊 Baptized',
            'date_of_baptism': '🌊 Date of Baptism',
            'has_received_first_communion': '🍞 First Communion',
            'date_of_communion': '🍞 Date of Communion',
            'is_confirmed': '🕊️ Confirmed',
            'date_confirmed': '🕊️ Date of Confirmation',
            'is_married': '💍 Married',
            'date_of_marriage': '💍 Date of Marriage',
            'services': '🛐 Services/Ministries',
            'apostolic_movement': '🕊️ Apostolic Movement',
            'is_the_member_a_leader_of_the_movement': '👑 Is Leader of Movement?',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Prefill phone fields with '255'
        self.fields['phone_number'].initial = '255'
        self.fields['emergency_contact_phone'].initial = '255'

        # If a field is required, add a star (*) to its label
        for field_name, field in self.fields.items():
            if field.required:
                field.label_suffix = ' *'


# Create a FormSet for ChurchMemberForm
ChurchMemberFormSet = formset_factory(ChurchMemberForm, extra=1, can_delete=True)

from django import forms
from settings.models import Community, ApostolicMovement  # Import ApostolicMovement
from .models import ChurchMember

class UpdateChurchMemberForm(forms.ModelForm):
    class Meta:
        model = ChurchMember
        exclude = ['passport', 'member_id']  # 'member_id' is auto-generated, no need to show it
        
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '👤 Enter Full Name',
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'custom-input',
                'type': 'date',
            }),
            'gender': forms.Select(attrs={
                'class': 'custom-input',
            }),
            'phone_number': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '📞 255XXXXXXXXX',  # Changed from +255
            }),
            'email': forms.EmailInput(attrs={
                'class': 'custom-input',
                'placeholder': '📧 Enter Gmail Address',
            }),
            'address': forms.Textarea(attrs={
                'class': 'custom-textarea',
                'placeholder': '🏠 Enter Full Address',
                'rows': 2,
            }),

            # 🌍 Community Field
            'community': forms.Select(attrs={
                'class': 'custom-input',
            }),

            # 🔵 Status Field (Active/Inactive)
            'status': forms.Select(attrs={
                'class': 'custom-input',
            }),

            # Baptism Fields
            'is_baptised': forms.CheckboxInput(attrs={
                'class': 'custom-checkbox',
            }),
            'date_of_baptism': forms.DateInput(attrs={
                'class': 'custom-input',
                'type': 'date',
            }),
            'baptism_certificate': forms.ClearableFileInput(attrs={
                'class': 'custom-file',
            }),

            # First Communion Fields
            'has_received_first_communion': forms.CheckboxInput(attrs={
                'class': 'custom-checkbox',
            }),
            'date_of_communion': forms.DateInput(attrs={
                'class': 'custom-input',
                'type': 'date',
            }),
            'communion_certificate': forms.ClearableFileInput(attrs={
                'class': 'custom-file',
            }),

            # Confirmation Fields
            'is_confirmed': forms.CheckboxInput(attrs={
                'class': 'custom-checkbox',
            }),
            'date_confirmed': forms.DateInput(attrs={
                'class': 'custom-input',
                'type': 'date',
            }),
            'confirmation_certificate': forms.ClearableFileInput(attrs={
                'class': 'custom-file',
            }),

            # Marriage Fields
            'is_married': forms.CheckboxInput(attrs={
                'class': 'custom-checkbox',
            }),
            'marital_status': forms.Select(attrs={
                'class': 'custom-input',
            }),
            'date_of_marriage': forms.DateInput(attrs={
                'class': 'custom-input',
                'type': 'date',
            }),
            'marriage_certificate': forms.ClearableFileInput(attrs={
                'class': 'custom-file',
            }),

            # Additional Information
            'spouse_name': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '❤️ Enter Spouse Name (if applicable)',
            }),
            'number_of_children': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '👶 Number of Children',
            }),
            'job': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '💼 Enter Job or Profession',
            }),
            'talent': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '🎨 Enter Talent (if applicable)',
            }),

            # 🛐 Services Field
            'services': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '🛐 Enter Services or Ministries (e.g., Choir, Sunday School)',
            }),

            # Emergency Contact
            'emergency_contact_name': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '📛 Emergency Contact Name',
            }),
            'emergency_contact_phone': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '📞 255XXXXXXXXX',  # Changed from +255
            }),

            # Other Details
            'disability': forms.Textarea(attrs={
                'class': 'custom-textarea',
                'placeholder': '♿ Any Disability (if applicable)',
                'rows': 2,
            }),
            'special_interests': forms.Textarea(attrs={
                'class': 'custom-textarea',
                'placeholder': '🌟 Special Interests (if applicable)',
                'rows': 2,
            }),

            # 🕊️ Apostolic Movement
            'apostolic_movement': forms.Select(attrs={
                'class': 'custom-input',
            }),

            # 👑 Is the Member a Leader of the Movement?
            'is_the_member_a_leader_of_the_movement': forms.CheckboxInput(attrs={
                'class': 'custom-checkbox',
            }),
        }

        labels = {
            'date_of_birth': '🎂 Date of Birth',
            'gender': '⚥ Gender',
            'community': '🌍 Community (Jumuiya)',
            'status': '🔵 Status',
            'is_baptised': '🌊 Baptized',
            'date_of_baptism': '🌊 Date of Baptism',
            'has_received_first_communion': '🍞 First Communion',
            'date_of_communion': '🍞 Date of Communion',
            'is_confirmed': '🕊️ Confirmed',
            'date_confirmed': '🕊️ Date of Confirmation',
            'is_married': '💍 Married',
            'date_of_marriage': '💍 Date of Marriage',
            'services': '🛐 Services/Ministries',
            'apostolic_movement': '🕊️ Apostolic Movement',
            'is_the_member_a_leader_of_the_movement': '👑 Is Leader of Movement?',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Changed initial values from +255 to 255
        self.fields['phone_number'].initial = '255'
        self.fields['emergency_contact_phone'].initial = '255'
        
        for field_name, field in self.fields.items():
            if field.required:
                field.label_suffix = ' *'
                
from django import forms
from .models import ChurchMember

class ChurchMemberPassportForm(forms.ModelForm):
    class Meta:
        model = ChurchMember
        fields = ['passport']
        widgets = {
            'passport': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'style': (
                    'border-radius: 50px; '  # Fully rounded corners
                    'padding: 15px; '       # Increase padding for better UX
                    'width: 100%; '         # Fit viewport width
                    'box-sizing: border-box; '  # Include padding/borders in width
                    'border: 1px solid #ccc; '  # Light border
                    'background-color: #f9f9f9; '  # Light gray background
                    'font-size: 16px; '     # Consistent font size
                    'outline: none; '       # Remove default focus outline
                ),
            }),
        }
        labels = {
            'passport': '🖼️ Upload Passport',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add consistent placeholder-like text for file input if desired
        self.fields['passport'].widget.attrs.update({
            'title': 'Choose a passport file',
        })


from django import forms
from .models import ChurchMember, Community, ApostolicMovement

class ChurchMemberRegistrationForm(forms.ModelForm):
    class Meta:
        model = ChurchMember
        exclude = ['status', 'member_id', 'agreed_to_terms']
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Enter your full name'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'placeholder': 'Select your date of birth'}),
            'gender': forms.Select(attrs={'placeholder': 'Select your gender'}),
            'phone_number': forms.TextInput(attrs={'placeholder': '255XXXXXXXXX', 'value': '255'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter your Gmail address'}),
            'address': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter your full address'}),
            'community': forms.Select(attrs={'placeholder': 'Select your community'}),
            'apostolic_movement': forms.Select(attrs={'placeholder': 'Select your apostolic movement'}),
            'is_the_member_a_leader_of_the_movement': forms.CheckboxInput(),
            'is_baptised': forms.CheckboxInput(),
            'date_of_baptism': forms.DateInput(attrs={'type': 'date', 'placeholder': 'Select baptism date'}),
            'baptism_certificate': forms.FileInput(attrs={'placeholder': 'Upload baptism certificate'}),
            'has_received_first_communion': forms.CheckboxInput(),
            'date_of_communion': forms.DateInput(attrs={'type': 'date', 'placeholder': 'Select communion date'}),
            'communion_certificate': forms.FileInput(attrs={'placeholder': 'Upload communion certificate'}),
            'is_confirmed': forms.CheckboxInput(),
            'date_confirmed': forms.DateInput(attrs={'type': 'date', 'placeholder': 'Select confirmation date'}),
            'confirmation_certificate': forms.FileInput(attrs={'placeholder': 'Upload confirmation certificate'}),
            'is_married': forms.CheckboxInput(),
            'marital_status': forms.Select(attrs={'placeholder': 'Select your marital status'}),
            'date_of_marriage': forms.DateInput(attrs={'type': 'date', 'placeholder': 'Select marriage date'}),
            'marriage_certificate': forms.FileInput(attrs={'placeholder': 'Upload marriage certificate'}),
            'spouse_name': forms.TextInput(attrs={'placeholder': 'Enter your spouse’s name'}),
            'number_of_children': forms.TextInput(attrs={'placeholder': 'Enter number of children'}),
            'job': forms.TextInput(attrs={'placeholder': 'Enter your job or profession'}),
            'talent': forms.TextInput(attrs={'placeholder': 'Enter your talent'}),
            'services': forms.TextInput(attrs={'placeholder': 'Enter church services you’re involved in'}),
            'emergency_contact_name': forms.TextInput(attrs={'placeholder': 'Enter emergency contact name'}),
            'emergency_contact_phone': forms.TextInput(attrs={'placeholder': '255XXXXXXXXX', 'value': '255'}),
            'disability': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter any disabilities'}),
            'special_interests': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter your special interests'}),
            'passport': forms.FileInput(attrs={'placeholder': 'Upload your passport photo'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set initial values for phone number fields
        self.fields['phone_number'].initial = '255'
        self.fields['emergency_contact_phone'].initial = '255'
        # Make optional fields not required
        optional_fields = [
            'email', 'community', 'apostolic_movement', 'date_of_baptism',
            'baptism_certificate', 'date_of_communion', 'communion_certificate',
            'date_confirmed', 'confirmation_certificate', 'date_of_marriage',
            'marriage_certificate', 'spouse_name', 'number_of_children',
            'talent', 'services', 'disability', 'special_interests', 'passport'
        ]
        for field in optional_fields:
            self.fields[field].required = False