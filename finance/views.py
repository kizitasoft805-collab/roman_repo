# finance/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from .utils import (
    get_offerings_data,
    get_tithes_data,
    get_special_contributions_data,  # <-- NEW
    get_asset_finance_data
)

def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

@login_required(login_url='login')
@user_passes_test(is_admin_or_superuser, login_url='login')
def finance_home(request):
    """
    View to display the finance dashboard with Offerings, Tithes,
    Special Contributions, and Church Assets data.
    """
    # Offerings Data (Chart.js)
    offerings_data = get_offerings_data()

    # Tithes Data (Chart.js)
    tithes_data = get_tithes_data()

    # Special Contributions Data (Chart.js)
    special_contributions_data = get_special_contributions_data()

    # Church Assets Data (Chart.js)
    asset_finance_data = get_asset_finance_data()

    context = {
        'offerings_data': offerings_data,
        'tithes_data': tithes_data,
        'special_contributions_data': special_contributions_data,  # Pass to template
        'asset_finance_data': asset_finance_data,
    }
    return render(request, 'finance/finance_home.html', context)

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.contrib import messages
from django.utils.timezone import now
from .models import Offerings
from .forms import OfferingsForm

# ✅ Custom Mixin to Restrict Access to Admins/Superusers
class AdminOrSuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (self.request.user.is_superuser or self.request.user.user_type == 'ADMIN')

    def handle_no_permission(self):
        from django.shortcuts import redirect
        return redirect('login')  # Redirect unauthorized users to login

class OfferingsCreateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, CreateView):
    """
    View to create a new offering.
    Only accessible by Admins and Superusers.
    """
    model = Offerings
    form_class = OfferingsForm
    template_name = 'finance/offering_form.html'
    success_url = reverse_lazy('offerings_list')  # Redirect to the offerings list after success

    def get_context_data(self, **kwargs):
        """
        Inject additional data into the template context.
        """
        context = super().get_context_data(**kwargs)
        print("✅ Step 1: Fetching context data")

        # Debugging: Print form fields
        print(f"Form fields: {self.form_class.Meta.fields}")

        return context

    def form_valid(self, form):
        """
        Customize form validation if necessary.
        """
        print("✅ Step 2: Inside form_valid method")

        # Debugging: Print form data before saving
        print("📌 Form Data Before Saving:")
        for field, value in form.cleaned_data.items():
            print(f"   🔹 {field}: {value}")

        # Assign the user creating the record
        form.instance.created_by = self.request.user
        print(f"👤 Offering Created By: {form.instance.created_by}")

        # Ensure the offering is assigned to the correct current year
        from settings.models import Year
        current_year = Year.objects.filter(is_current=True).first()
        if current_year:
            form.instance.year = current_year
            print(f"📅 Current Year Detected: {current_year.year}")
        else:
            print("⚠️ No current year found!")

        response = super().form_valid(form)

        print("✅ Step 3: Form saved successfully")
        messages.success(self.request, "✅ Offering record created successfully.")

        return response

    def form_invalid(self, form):
        """
        Handle invalid form submission.
        """
        print("❌ Step 4: Form submission failed! Debugging errors...")

        # Debugging: Print form errors
        for field, errors in form.errors.items():
            print(f"   ❌ {field}: {errors}")

        messages.error(self.request, "❌ Error: Please check the form fields.")

        return super().form_invalid(form)


from django.utils.timezone import now
from django.utils.timesince import timesince
from django.views.generic import ListView
from django.db.models import Sum
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Offerings
from settings.models import Year
from members.models import ChurchMember

# ✅ Custom Mixin to Restrict Access to Admins/Superusers
class AdminOrSuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (self.request.user.is_superuser or self.request.user.user_type == 'ADMIN')

    def handle_no_permission(self):
        from django.shortcuts import redirect
        return redirect('login')  # Redirect unauthorized users to login

class OfferingsListView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, ListView):
    """
    View to list all offerings from all years.
    Only accessible by Admins and Superusers.
    """
    model = Offerings
    template_name = "finance/offerings_list.html"
    context_object_name = "offerings"
    ordering = ['-date_given']  # Display newest offerings first

    def get_context_data(self, **kwargs):
        """
        Add additional data to the template context.
        """
        context = super().get_context_data(**kwargs)

        # Retrieve all offerings
        offerings_qs = Offerings.objects.all().order_by('-date_given')
        context["offerings"] = offerings_qs

        # Retrieve all years
        context["years"] = Year.objects.all()

        # Retrieve all active church members for collected_by filter
        context["collected_by_members"] = ChurchMember.objects.filter(status="Active")

        # Retrieve all active church leaders for recorded_by filter
        context["recorded_by_leaders"] = ChurchMember.objects.filter(leader__isnull=False, status="Active")

        # Calculate total amount
        context["total_offerings"] = offerings_qs.aggregate(Sum('amount'))['amount__sum'] or 0

        # Annotate offerings with time since created and updated
        for offering in context["offerings"]:
            offering.time_since_created = timesince(offering.date_created, now())
            offering.time_since_updated = timesince(offering.date_updated, now())

        return context

from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import UpdateView
from django.contrib import messages
from django.utils.timezone import now
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Offerings
from .forms import OfferingsForm

# ✅ Custom Mixin to Restrict Access to Admins/Superusers
class AdminOrSuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (self.request.user.is_superuser or self.request.user.user_type == 'ADMIN')

    def handle_no_permission(self):
        return redirect('login')  # Redirect unauthorized users to login

class OfferingsUpdateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, UpdateView):
    """
    View to update an existing offering record.
    Only accessible by Admins and Superusers.
    """
    model = Offerings
    form_class = OfferingsForm
    template_name = "finance/offering_form.html"

    def form_valid(self, form):
        """
        Logic before saving the updated offering.
        """
        offering = form.save(commit=False)
        offering.date_updated = now()  # Update the timestamp
        offering.save()
        messages.success(self.request, "✅ Offering record updated successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        """
        Redirect to the list of offerings after updating.
        """
        return reverse_lazy('offerings_list')

from django.urls import reverse_lazy
from django.views.generic import DeleteView
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Offerings

# ✅ Custom Mixin to Restrict Access to Admins/Superusers
class AdminOrSuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and (self.request.user.is_superuser or self.request.user.user_type == 'ADMIN')

    def handle_no_permission(self):
        return redirect('login')  # Redirect unauthorized users to login

class OfferingsDeleteView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, DeleteView):
    """
    View to delete an existing offering record.
    Only accessible by Admins and Superusers.
    """
    model = Offerings
    template_name = "finance/offerings_confirm_delete.html"
    success_url = reverse_lazy('offerings_list')  # Redirect after deletion

    def delete(self, request, *args, **kwargs):
        """
        Override delete method to add a success message.
        """
        messages.success(request, "✅ Offering record deleted successfully.")
        return super().delete(request, *args, **kwargs)

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Tithe
from .forms import TitheForm, TitheFormSet

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def create_multiple_tithes(request):
    """
    View to create multiple tithes at once using formsets.
    Only accessible to Admins and Superusers.
    """
    print("🚀 Entered create_multiple_tithes view")

    if request.method == 'POST':
        print("📥 Handling POST request...")
        formset = TitheFormSet(request.POST)
        print("✅ Formset initialized with POST data")

        if formset.is_valid():
            print("🎯 Formset is valid. Saving data...")
            formset.save()
            messages.success(request, "✅ Tithes successfully created!")
            print("💾 Tithes saved successfully!")
            return redirect('tithe_list')  # Redirect after saving
        else:
            print("❌ Formset validation failed")
            print("📝 Formset errors:", formset.errors)

    else:
        print("📄 Handling GET request...")
        formset = TitheFormSet(queryset=Tithe.objects.none())
        print("✅ Empty formset initialized for new entries")

    return render(request, 'finance/create_multiple_tithes.html', {'formset': formset})

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Tithe
from .forms import TitheForm

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def create_or_update_tithe(request, tithe_id=None):
    """
    View to create or update a tithe.
    Only accessible to Admins and Superusers.
    If tithe_id is provided, the view will update an existing tithe.
    Otherwise, it will create a new tithe.
    """
    if tithe_id:
        tithe = get_object_or_404(Tithe, id=tithe_id)
        action = "Update Tithe"
    else:
        tithe = None
        action = "Create Tithe"

    if request.method == 'POST':
        form = TitheForm(request.POST, instance=tithe)
        if form.is_valid():
            form.save()
            messages.success(request, f"✅ Tithe successfully {'updated' if tithe_id else 'created'}!")
            return redirect('tithe_list')  # Redirect to the tithe list view after saving
        else:
            messages.error(request, "❌ Please correct the errors in the form.")
    else:
        form = TitheForm(instance=tithe)

    return render(request, 'finance/create_or_update_tithe.html', {
        'form': form,
        'action': action,
        'tithe': tithe,
    })


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from settings.models import Year
from finance.models import Tithe

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 🔍 View to List All Tithes
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def tithe_list(request):
    """
    View to display all tithes, accessible only to Admins and Superusers.
    """
    tithes = Tithe.objects.all().order_by('-date_given')
    years = Year.objects.all().order_by('-year')  # Get all years

    return render(request, 'finance/tithe_list.html', {
        'tithes': tithes,
        'years': years,
    })

# ❌ View to Delete a Specific Tithe
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def delete_tithe(request, tithe_id):
    """
    View to delete a specific tithe, accessible only to Admins and Superusers.
    """
    tithe = get_object_or_404(Tithe, id=tithe_id)

    if request.method == 'POST':
        tithe.delete()
        messages.success(request, "✅ Tithe successfully deleted!")
        return redirect('tithe_list')  # Redirect to the tithe list after deletion
    else:
        messages.warning(request, "⚠️ Are you sure you want to delete this tithe?")

    return render(request, 'finance/delete_tithe.html', {'tithe': tithe})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.urls import reverse
from .models import FacilityRenting
from .forms import FacilityRentingForm

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 🏠 View to Create a New Facility Renting
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def facility_renting_create(request):
    """
    View for creating a new facility renting, accessible only to Admins and Superusers.
    """
    if request.method == 'POST':
        form = FacilityRentingForm(request.POST)
        if form.is_valid():
            renting = form.save(commit=False)
            renting.save()
            messages.success(request, '✅ Facility renting record created successfully.')
            return redirect('facility_renting_list')
        else:
            messages.error(request, '❌ Failed to create record. Please check the form fields.')
    else:
        form = FacilityRentingForm()

    context = {
        'form': form,
        'title': 'Create Facility Renting',
        'submit_text': 'Create Record'
    }
    return render(request, 'finance/facility_renting_form.html', context)

# 🔄 View to Update an Existing Facility Renting
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def facility_renting_update(request, pk):
    """
    View for updating an existing facility renting, accessible only to Admins and Superusers.
    """
    renting = get_object_or_404(FacilityRenting, pk=pk)

    if request.method == 'POST':
        form = FacilityRentingForm(request.POST, instance=renting)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Facility renting record updated successfully.')
            return redirect('facility_renting_list')
        else:
            messages.error(request, '❌ Failed to update record. Please check the form fields.')
    else:
        form = FacilityRentingForm(instance=renting)

    context = {
        'form': form,
        'title': 'Update Facility Renting',
        'submit_text': 'Update Record',
        'renting': renting
    }
    return render(request, 'finance/facility_renting_form.html', context)

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from properties.models import ChurchAsset
from settings.models import Year
from finance.models import FacilityRenting

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 📋 View to List All Facility Rentings
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def facility_renting_list(request):
    """
    View to display all facility renting records, accessible only to Admins and Superusers.
    """
    rentings = FacilityRenting.objects.all().order_by('-date_rented')
    years = Year.objects.all().order_by('-year')
    properties = ChurchAsset.objects.filter(asset_type__in=['Building', 'Electronics', 'Equipment', 'Vehicle'])

    context = {
        'rentings': rentings,
        'years': years,
        'properties': properties,
        'title': 'Facility Rentings'
    }
    return render(request, 'finance/facility_renting_list.html', context)

# 🗑️ View to Delete a Facility Renting Record
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def facility_renting_delete(request, pk):
    """
    View to delete a specific Facility Renting record, accessible only to Admins and Superusers.
    """
    renting = get_object_or_404(FacilityRenting, pk=pk)

    if request.method == "POST":
        renting.delete()
        messages.success(request, "✅ Facility renting deleted successfully!")
        return redirect('facility_renting_list')

    return render(request, 'finance/facility_renting_delete.html', {'renting': renting})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .forms import SpecialContributionForm
from .models import SpecialContribution

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# ➕ View to Add or Update Special Contributions
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def special_contribution_form(request, pk=None):
    """
    View to create or update a special contribution.
    Only accessible to Admins and Superusers.
    """
    if pk:
        # 📝 Update Mode
        contribution = get_object_or_404(SpecialContribution, pk=pk)
        form = SpecialContributionForm(request.POST or None, instance=contribution)
        title = "✏️ Update Special Contribution"
        success_message = "✅ Special contribution updated successfully!"
    else:
        # ➕ Create Mode
        contribution = None
        form = SpecialContributionForm(request.POST or None)
        title = "➕ Add Special Contribution"
        success_message = "🎉 Special contribution added successfully!"

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, success_message)
        return redirect('special_contribution_list')

    return render(request, 'finance/special_contribution_form.html', {
        'form': form,
        'title': title,
        'is_update': pk is not None
    })

# 🗑️ View to Delete a Special Contribution
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def special_contribution_delete(request, pk):
    """
    View to delete a special contribution.
    Only accessible to Admins and Superusers.
    """
    contribution = get_object_or_404(SpecialContribution, pk=pk)

    if request.method == 'POST':
        contribution.delete()
        messages.success(request, '🗑️ Special contribution deleted successfully!')
        return redirect('special_contribution_list')

    return render(request, 'finance/special_contribution_delete.html', {
        'contribution': contribution
    })


from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import SpecialContribution

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 📋 View to List All Special Contributions
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def special_contribution_list(request):
    """
    View to list all special contributions.
    Only accessible to Admins and Superusers.
    """
    contributions = SpecialContribution.objects.all().order_by('-date_created')
    
    return render(request, 'finance/special_contribution_list.html', {
        'contributions': contributions
    })

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import DonationItemFund, SpecialContribution
from .forms import DonationItemFundForm
from settings.models import Year

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 📝 View to Create or Update Donation Item Fund
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def donation_item_fund_form(request, contribution_id, pk=None):
    """
    View to create or update a donation item fund.
    Only accessible to Admins and Superusers.
    """
    contribution = get_object_or_404(SpecialContribution, pk=contribution_id)
    instance = get_object_or_404(DonationItemFund, pk=pk) if pk else None

    if request.method == 'POST':
        form = DonationItemFundForm(request.POST, instance=instance)
        if form.is_valid():
            donation_item = form.save(commit=False)
            donation_item.contribution_type = contribution
            donation_item.save()

            action = "updated" if instance else "created"
            messages.success(request, f"🎉 Donation Item Fund {action} successfully!")
            return redirect('special_contribution_list')
    else:
        form = DonationItemFundForm(instance=instance)

    return render(request, 'finance/donation_item_fund_form.html', {
        'form': form,
        'contribution': contribution,
        'is_update': pk is not None
    })

# 📋 View to List Donation Item Funds for a Specific Contribution
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def donation_item_fund_list(request, contribution_id):
    """
    View to list all donation item funds related to a specific special contribution.
    Only accessible to Admins and Superusers.
    """
    contribution = get_object_or_404(SpecialContribution, pk=contribution_id)
    donation_items = DonationItemFund.objects.filter(contribution_type=contribution).order_by('-id')
    years = Year.objects.all().order_by('-year')
    
    # Get the current year
    current_year = Year.objects.filter(is_current=True).first()

    context = {
        'contribution': contribution,
        'donation_items': donation_items,
        'years': years,
        'current_year': current_year.year if current_year else None,
    }
    return render(request, 'finance/donation_item_fund_list.html', context)

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from settings.models import Year
from finance.models import SpecialContribution, DonationItemFund

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 🗑️ View to Delete a Donation Item Fund
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def donation_item_fund_delete(request, contribution_id, pk):
    """
    View to handle the deletion of a DonationItemFund associated with a specific SpecialContribution.
    Only accessible to Admins and Superusers.
    """
    contribution = get_object_or_404(SpecialContribution, pk=contribution_id)
    donation_item_fund = get_object_or_404(DonationItemFund, pk=pk, contribution_type=contribution)

    if request.method == 'POST':
        donation_item_fund.delete()
        messages.success(request, "🗑️ Donation Item Fund deleted successfully!")
        return redirect('donation_item_fund_list', contribution_id=contribution.id)

    return render(request, 'finance/donation_item_fund_delete.html', {
        'donation_item_fund': donation_item_fund,
        'contribution': contribution
    })

# 📋 View to List All Donation Item Funds Across Contributions
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def all_donation_item_funds(request):
    """
    View to display all donation item funds grouped by special contributions.
    Only accessible to Admins and Superusers.
    """
    contributions = SpecialContribution.objects.all()
    years = Year.objects.all().order_by('-year')

    contribution_data = {
        contribution: DonationItemFund.objects.filter(contribution_type=contribution).order_by('-date_created')
        for contribution in contributions
    }

    context = {
        'contribution_data': contribution_data,
        'contributions': contributions,
        'years': years,
        'title': 'All Donation Item Funds'
    }

    return render(request, 'finance/all_donation_item_funds.html', context)
