# settings/forms.py

from django import forms
from .models import Year

class YearForm(forms.ModelForm):
    class Meta:
        model = Year
        fields = ['year', 'is_current']
        widgets = {
            'year': forms.Select(attrs={
                'class': 'form-control',
                'style': (
                    'border-radius: 10px; '          # Rounded corners
                    'padding: 12px; '               # Padding for a better touch target
                    'width: 100%; '                 # Full width for responsive design
                    'max-width: 600px; '            # Optional maximum width for larger viewports
                    'box-sizing: border-box; '      # Ensure padding is included in the width
                ),
            }),
            'is_current': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
                'style': (
                    'transform: scale(1.2); '       # Slightly larger checkbox
                    'margin-top: 10px; '            # Add spacing above checkbox
                ),
            }),
        }
        labels = {
            'year': 'Select Year',
            'is_current': 'Set as Current Year',
        }

from django import forms
from .models import Zone

class ZoneForm(forms.ModelForm):
    """
    Form to create or update a church zone (Kanda) with iPhone-like styling.
    """
    class Meta:
        model = Zone
        fields = ['name', 'description', 'location']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '🏡 Enter Zone Name',
                'autocomplete': 'off',
            }),
            'description': forms.Textarea(attrs={
                'class': 'custom-textarea',
                'placeholder': '📝 Enter Description',
                'rows': 3,
            }),
            'location': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '📍 Enter Location',
                'autocomplete': 'off',
            }),
        }

from django import forms
from .models import Community

class CommunityForm(forms.ModelForm):
    """
    Form to create or update a church community (Jumuiya) with iPhone-like styling.
    """
    class Meta:
        model = Community
        fields = ['name', 'zone', 'location', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '🏷️ Enter Community Name',
                'autocomplete': 'off',
            }),
            'zone': forms.Select(attrs={
                'class': 'custom-input',
                'placeholder': '📍 Select Zone',
            }),
            'location': forms.TextInput(attrs={
                'class': 'custom-input',
                'placeholder': '📍 Enter Community Location',
                'autocomplete': 'off',
            }),
            'description': forms.Textarea(attrs={
                'class': 'custom-textarea',
                'placeholder': '📝 Enter Description',
                'rows': 3,
            }),
        }

from django import forms
from .models import ChurchLocation

class ChurchLocationForm(forms.ModelForm):
    """
    Form for entering church location manually or via map selection.
    """
    latitude = forms.FloatField(
        widget=forms.TextInput(attrs={
            'placeholder': '📍 Enter Latitude',
            'style': 'width: 100%; padding: 12px; border-radius: 25px; text-align: center;'
        })
    )
    longitude = forms.FloatField(
        widget=forms.TextInput(attrs={
            'placeholder': '📍 Enter Longitude',
            'style': 'width: 100%; padding: 12px; border-radius: 25px; text-align: center;'
        })
    )

    class Meta:
        model = ChurchLocation
        fields = ['latitude', 'longitude']


from django import forms
from .models import ApostolicMovement

class ApostolicMovementForm(forms.ModelForm):
    class Meta:
        model = ApostolicMovement
        fields = ['name', 'movement_type', 'description', 'established_date']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '✝️ Enter Movement Name...',
                'style': 'width: 100%; padding: 12px; border-radius: 15px; border: 1px solid #ccc; font-size: 16px;'
            }),
            'movement_type': forms.Select(attrs={
                'class': 'form-control',
                'style': 'width: 100%; padding: 12px; border-radius: 15px; border: 1px solid #ccc; font-size: 16px;'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '📝 Describe the movement in detail...',
                'rows': 4,
                'style': 'width: 100%; padding: 12px; border-radius: 15px; border: 1px solid #ccc; font-size: 16px; resize: none;'
            }),
            'established_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'style': 'width: 100%; padding: 12px; border-radius: 15px; border: 1px solid #ccc; font-size: 16px;'
            }),
        }