from django import forms
from .models import Offerings
from django.utils.timezone import now
from members.models import ChurchMember
from leaders.models import Leader  # Import Leader model

class OfferingsForm(forms.ModelForm):
    """
    Form for creating an offering entry.
    """

    class Meta:
        model = Offerings
        fields = ['date_given', 'service_time', 'amount', 'collected_by', 'recorded_by', 'mass_name', 'notes']
        widgets = {
            # 📅 Date Given (Default Today)
            'date_given': forms.DateInput(
                attrs={
                    'class': 'form-control',
                    'type': 'date',
                    'value': now().strftime('%Y-%m-%d'),  # Default date to today
                    'style': 'border-radius: 50px; padding: 10px;',
                }
            ),

            # ⏰ Service Time (Dropdown)
            'service_time': forms.Select(
                attrs={
                    'class': 'form-control',
                    'style': 'border-radius: 50px; padding: 10px;',
                }
            ),

            # 💰 Amount Input
            'amount': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter amount collected...',
                    'style': 'border-radius: 50px; padding: 10px;',
                }
            ),

            # 📖 Mass Name Input
            'mass_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter mass name...',
                    'style': 'border-radius: 50px; padding: 10px;',
                }
            ),

            # 🗒️ Notes Textarea
            'notes': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Additional notes (optional)...',
                    'rows': 3,
                    'style': 'border-radius: 15px; padding: 10px;',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        """
        Custom initialization for dynamically loading church members in choices.
        - "Collected By" will contain all active members with ✅.
        - "Recorded By" will contain only leaders who are active with ✅.
        """
        super().__init__(*args, **kwargs)

        # Load active church members into "Collected By" dropdown with ✅
        active_members = ChurchMember.objects.filter(status="Active")
        self.fields['collected_by'].choices = [("", "Select collector...")] + [
            (member.pk, f"✅ {member.full_name}") for member in active_members
        ]

        # Load only active leaders into "Recorded By" dropdown with ✅
        active_leaders = ChurchMember.objects.filter(leader__isnull=False, status="Active")
        self.fields['recorded_by'].choices = [("", "Select recorder (Leader Only)...")] + [
            (leader.pk, f"✅ {leader.full_name}") for leader in active_leaders
        ]

        # Apply styles
        for field_name in ['collected_by', 'recorded_by']:
            self.fields[field_name].widget.attrs.update({
                'class': 'form-control',
                'style': 'border-radius: 50px; padding: 10px;',
            })


from django import forms
from django.forms import modelformset_factory
from .models import Tithe
from members.models import ChurchMember

class TitheForm(forms.ModelForm):
    class Meta:
        model = Tithe
        fields = ['member', 'amount', 'payment_method', 'date_given', 'purpose']

        widgets = {
            'member': forms.Select(attrs={
                'class': 'form-control member-select',
                'style': 'width: 100%; padding: 10px; border-radius: 8px;',
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '💰 Enter Amount in TZS',
                'style': 'width: 100%; padding: 10px; border-radius: 8px;',
            }),
            'payment_method': forms.Select(attrs={
                'class': 'form-control',
                'style': 'width: 100%; padding: 10px; border-radius: 8px;',
            }),
            'date_given': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control',
                'style': 'width: 100%; padding: 10px; border-radius: 8px;',
            }),
            'purpose': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '✍️ Purpose of the Tithe',
                'rows': 4,
                'style': 'width: 100%; padding: 10px; border-radius: 8px; resize: none;',
            }),
        }

    def __init__(self, *args, **kwargs):
        super(TitheForm, self).__init__(*args, **kwargs)
        # ✅ Filter Active Members
        active_members = ChurchMember.objects.filter(status='Active')
        self.fields['member'].queryset = active_members

        # ✅ Add Green Tick Emoji (✔️) for Active Members
        self.fields['member'].choices = [
            (member.id, f"✔️ {member.full_name}") for member in active_members
        ]


# ✅ Formset to Handle Multiple Tithes
TitheFormSet = modelformset_factory(
    Tithe,
    form=TitheForm,
    extra=1,  # Default 1 empty form, can be adjusted
    can_delete=True  # Allow deleting forms if needed
)

from django import forms
from .models import FacilityRenting
from properties.models import ChurchAsset

class FacilityRentingForm(forms.ModelForm):
    class Meta:
        model = FacilityRenting
        fields = ['property_rented', 'rentor_name', 'amount', 'date_rented', 'end_date', 'purpose']  # ✅ Added 'end_date'

        # 🌟 Base Styles for All Fields
        base_style = 'padding: 14px; border-radius: 15px; border: 1px solid #ccc; width: 100%; box-sizing: border-box;'

        widgets = {
            'property_rented': forms.Select(attrs={
                'class': 'form-control iphone-style',
                'placeholder': '🏠 Select Property',
                'style': base_style,
            }),
            'rentor_name': forms.TextInput(attrs={
                'class': 'form-control iphone-style',
                'placeholder': "👤 Enter Rentor's Name",
                'style': base_style,
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control iphone-style',
                'placeholder': '💰 Enter Amount (TZS)',
                'style': base_style,
                'min': '0',
                'step': '0.01',
            }),
            'date_rented': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control iphone-style',
                'placeholder': '📆 Select Rental Date',
                'style': base_style,
            }),
            'end_date': forms.DateInput(attrs={  # ✅ Added End Date Field
                'type': 'date',
                'class': 'form-control iphone-style',
                'placeholder': '📅 Select End Date',
                'style': base_style,
            }),
            'purpose': forms.Textarea(attrs={
                'class': 'form-control iphone-style',
                'placeholder': '🎯 Enter Purpose for Renting',
                'style': base_style + ' height: 100px; resize: none;',
                'rows': 4,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ Filter allowed church assets
        allowed_asset_types = ['Building', 'Electronics', 'Equipment', 'Vehicle']
        self.fields['property_rented'].queryset = ChurchAsset.objects.filter(
            asset_type__in=allowed_asset_types
        )

        # ✅ Labels and Help Texts
        self.fields['property_rented'].label = "🏠 Select Property"
        self.fields['property_rented'].help_text = "Choose the property to be rented"

        self.fields['rentor_name'].label = "👤 Rentor's Name"
        self.fields['rentor_name'].help_text = "Enter the full name of the person renting"

        self.fields['amount'].label = "💰 Amount (TZS)"
        self.fields['amount'].help_text = "Enter the rental amount in Tanzanian Shillings"

        self.fields['date_rented'].label = "📆 Rental Date"
        self.fields['date_rented'].help_text = "Select the date of renting"

        # 🎯 Purpose Field Label & Help Text
        self.fields['purpose'].label = "🎯 Purpose of Renting"
        self.fields['purpose'].help_text = "Briefly describe the purpose of renting the facility"

        # 📅 End Date Field Label & Help Text
        self.fields['end_date'].label = "📅 Rental End Date"
        self.fields['end_date'].help_text = "Specify the date when the rental will end"


from django import forms
from .models import SpecialContribution

class SpecialContributionForm(forms.ModelForm):
    class Meta:
        model = SpecialContribution
        fields = ['name', 'description']

        # 🎨 Styling with Inline CSS for iPhone-like Design
        base_style = 'padding: 14px; border-radius: 15px; border: 1px solid #ccc; width: 100%; box-sizing: border-box;'

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control iphone-style',
                'placeholder': '🏷️ Enter Contribution Name',
                'style': base_style,
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control iphone-style',
                'placeholder': '📝 Enter Contribution Description',
                'style': base_style + ' height: 100px; resize: none;',
                'rows': 4,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].label = "🏷️ Contribution Name"
        self.fields['description'].label = "📝 Description"


from django import forms
from .models import DonationItemFund

class DonationItemFundForm(forms.ModelForm):
    class Meta:
        model = DonationItemFund
        fields = ['period', 'mass_name', 'amount', 'notes']  # ✅ Added 'amount'

        # 🌟 Stylish Widgets
        widgets = {
            'period': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '📅 Enter Period (e.g., Q1 2024, January 2024)',
                'style': 'padding: 12px; border-radius: 8px; border: 1px solid #ccc;'
            }),
            'mass_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '⛪ Enter Mass Name',
                'style': 'padding: 12px; border-radius: 8px; border: 1px solid #ccc;'
            }),
            'amount': forms.NumberInput(attrs={  # ✅ Amount Field Styling
                'class': 'form-control',
                'placeholder': '💰 Enter Amount Obtained',
                'style': 'padding: 12px; border-radius: 8px; border: 1px solid #ccc;',
                'min': '0',
                'step': '0.01'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': '📝 Enter Notes (optional)',
                'style': 'padding: 12px; border-radius: 8px; border: 1px solid #ccc; height: 100px;',
                'rows': 4,
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Optional: Add custom labels
        self.fields['amount'].label = "💰 Amount Obtained"
