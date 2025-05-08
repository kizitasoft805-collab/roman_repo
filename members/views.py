from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import ChurchMember
from .forms import ChurchMemberFormSet

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import ChurchMember
from .forms import ChurchMemberFormSet

from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import ChurchMember
from .forms import ChurchMemberFormSet
from sms.utils import send_sms  # Import Beem SMS function

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 🚀 Create/Update Church Members (Restricted to Admin & Superuser)
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def create_or_update_church_member(request):
    """
    View for creating or updating multiple church members at once.
    Sends an SMS to each new member upon successful creation.
    Sets agreed_to_terms to True for each member.
    """
    if request.method == 'POST':
        formset = ChurchMemberFormSet(request.POST, request.FILES)

        if formset.is_valid():
            new_members = []  # Store newly created members for SMS sending

            try:
                for form in formset:
                    if form.cleaned_data:
                        church_member = form.save(commit=False)  # Save the form but don't commit to DB yet
                        church_member.agreed_to_terms = True  # Set agreed_to_terms to True
                        church_member.save()  # Now save to the database
                        form.save_m2m()  # Save any many-to-many relationships (if applicable)
                        new_members.append(church_member)  # Add to list for SMS

                # ✅ Send SMS to each newly created member
                for member in new_members:
                    sms_message = f"Habari {member.full_name}, karibu katika application yetu ya parokia ya mkwawa, " \
                                  f"kama unatumia smartphone unaweza kupata akaunti yako mwenyewe kwa kutumia " \
                                  f"utambulisho wako ID (Usimpe yeyote!!) {member.member_id}, kwa kutumia link(bonyeza link hii hapa) " \
                                  f"https://parishmkwawa.com/accounts/request-account/"

                    # ✅ Now pass `member` as the third argument
                    response = send_sms(to=member.phone_number, message=sms_message, member=member)

                    # ✅ Log response for debugging
                    print(f"📩 SMS sent to {member.phone_number} (Request ID: {response.get('request_id', 'N/A')}): {response}")

                messages.success(request, '✅ Church members saved successfully & SMS notifications sent!')
                return redirect('church_member_list')

            except ValidationError as e:
                for msg in e.messages:
                    messages.error(request, f"❌ {msg}")
                return render(request, 'members/church_member_form.html', {'formset': formset})

        else:
            messages.error(request, '❌ Failed to save church members. Please correct the errors below.')

    else:
        formset = ChurchMemberFormSet()

    return render(request, 'members/church_member_form.html', {'formset': formset})

def validate_member_data(form):
    """
    Validate the ChurchMember form before saving.
    """
    if not form.cleaned_data:
        return []  # If no data, return an empty list

    cleaned_data = form.cleaned_data  # Get cleaned form data
    errors = []

    is_baptised = cleaned_data.get("is_baptised", False)
    has_received_first_communion = cleaned_data.get("has_received_first_communion", False)
    is_confirmed = cleaned_data.get("is_confirmed", False)
    is_married = cleaned_data.get("is_married", False)
    marital_status = cleaned_data.get("marital_status", "Single")

    # ❌ A member cannot receive First Communion without being baptized
    if has_received_first_communion and not is_baptised:
        errors.append("A member cannot receive First Communion without being baptized.")

    # ❌ A member cannot be confirmed without First Communion and Baptism
    if is_confirmed and (not has_received_first_communion or not is_baptised):
        errors.append("A member cannot be confirmed without being baptized and receiving First Communion.")

    # ❌ A member cannot be married without Confirmation, First Communion, and Baptism
    if is_married and (not is_confirmed or not has_received_first_communion or not is_baptised):
        errors.append("A married member must be baptized, have First Communion, and be confirmed.")

    # ❌ If marital status is "Married", the member should be marked as married
    if marital_status == "Married" and not is_married:
        errors.append("A member with 'Married' status must also be marked as married.")

    return errors

from django.shortcuts import render
from django.utils.timezone import now, localtime
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
import pytz

from .models import ChurchMember
from settings.models import Community, Zone  # Import related models

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 🌍 Set Tanzania timezone
TZ_TZ = pytz.timezone('Africa/Dar_es_Salaam')

# ⏱️ Time Formatter for Displaying "Since Created"
def format_time_since(created_date):
    """
    Returns a user-friendly time format based on Tanzania timezone.
    """
    if not created_date:
        return "N/A"

    # Convert stored UTC time to Tanzania timezone
    created_date = localtime(created_date, timezone=TZ_TZ)
    current_time = localtime(now(), timezone=TZ_TZ)

    time_difference = current_time - created_date
    seconds = time_difference.total_seconds()

    if seconds < 60:
        return "Just now"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        return f"Since {minutes} minute{'s' if minutes > 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds // 3600)
        return f"Since {hours} hour{'s' if hours > 1 else ''} ago"
    elif seconds < 604800:
        days = int(seconds // 86400)
        return f"Since {days} day{'s' if days > 1 else ''} ago"
    elif seconds < 2419200:
        weeks = int(seconds // 604800)
        return f"Since {weeks} week{'s' if weeks > 1 else ''} ago"
    elif seconds < 29030400:
        months = int(seconds // 2419200)
        return f"Since {months} month{'s' if months > 1 else ''} ago"
    else:
        years = int(seconds // 29030400)
        return f"Since {years} year{'s' if years > 1 else ''} ago"

# ✅ View Restricted to Admins & Superusers
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def church_member_list(request):
    """
    View to display and filter the list of church members, sorted alphabetically by full name.
    Only accessible to Admins and Superusers.
    """
    # Get query parameters
    name_query = request.GET.get('name', '').strip()
    gender_query = request.GET.get('gender', '').strip()
    community_query = request.GET.get('community', '').strip()
    zone_query = request.GET.get('zone', '').strip()

    # Retrieve only Active members and order by full_name alphabetically
    church_members = ChurchMember.objects.select_related('community__zone').filter(status="Active").order_by('full_name')

    # Apply Filters
    if name_query:
        church_members = church_members.filter(
            Q(full_name__icontains=name_query) | Q(member_id__icontains=name_query)
        )

    if gender_query:
        church_members = church_members.filter(gender=gender_query)

    if community_query:
        church_members = church_members.filter(community_id=community_query)

    if zone_query:
        church_members = church_members.filter(community__zone_id=zone_query)

    # Calculate "Since Created" for each member
    for member in church_members:
        member.time_since_created = format_time_since(member.date_created)

    # Totals
    total_members = church_members.count()
    total_males = church_members.filter(gender='Male').count()
    total_females = church_members.filter(gender='Female').count()

    # Get distinct communities and zones for dropdowns
    communities = Community.objects.all()
    zones = Zone.objects.all()

    context = {
        'church_members': church_members,
        'total_members': total_members,
        'total_males': total_males,
        'total_females': total_females,
        'communities': communities,
        'zones': zones,
        'name_query': name_query,
        'gender_query': gender_query,
        'community_query': community_query,
        'zone_query': zone_query,
    }

    return render(request, 'members/church_member_list.html', context)

from django.shortcuts import render
from django.utils.timezone import now, localtime
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
import pytz

from .models import ChurchMember
from settings.models import Community, Zone  # Import related models

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 🌍 Set Tanzania timezone
TZ_TZ = pytz.timezone('Africa/Dar_es_Salaam')

# ⏱️ Time Formatter for Displaying "Since Created"
def format_time_since(created_date):
    """
    Returns a user-friendly time format based on Tanzania timezone.
    """
    if not created_date:
        return "N/A"

    # Convert stored UTC time to Tanzania timezone
    created_date = localtime(created_date, timezone=TZ_TZ)
    current_time = localtime(now(), timezone=TZ_TZ)

    time_difference = current_time - created_date
    seconds = time_difference.total_seconds()

    if seconds < 60:
        return "Just now"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        return f"Since {minutes} minute{'s' if minutes > 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds // 3600)
        return f"Since {hours} hour{'s' if hours > 1 else ''} ago"
    elif seconds < 604800:
        days = int(seconds // 86400)
        return f"Since {days} day{'s' if days > 1 else ''} ago"
    elif seconds < 2419200:
        weeks = int(seconds // 604800)
        return f"Since {weeks} week{'s' if weeks > 1 else ''} ago"
    elif seconds < 29030400:
        months = int(seconds // 2419200)
        return f"Since {months} month{'s' if months > 1 else ''} ago"
    else:
        years = int(seconds // 29030400)
        return f"Since {years} year{'s' if years > 1 else ''} ago"

# ✅ View Restricted to Admins & Superusers
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def inactive_church_member_list(request):
    """
    View to display and filter the list of inactive church members, sorted alphabetically by full name.
    Only accessible to Admins and Superusers.
    """
    # Get query parameters
    name_query = request.GET.get('name', '').strip()
    gender_query = request.GET.get('gender', '').strip()
    community_query = request.GET.get('community', '').strip()
    zone_query = request.GET.get('zone', '').strip()

    # Retrieve only Inactive members and order by full_name alphabetically
    church_members = ChurchMember.objects.select_related('community__zone').filter(status="Inactive").order_by('full_name')

    # Apply Filters
    if name_query:
        church_members = church_members.filter(
            Q(full_name__icontains=name_query) | Q(member_id__icontains=name_query)
        )

    if gender_query:
        church_members = church_members.filter(gender=gender_query)

    if community_query:
        church_members = church_members.filter(community_id=community_query)

    if zone_query:
        church_members = church_members.filter(community__zone_id=zone_query)

    # Calculate "Since Created" for each member
    for member in church_members:
        member.time_since_created = format_time_since(member.date_created)

    # Totals
    total_members = church_members.count()
    total_males = church_members.filter(gender='Male').count()
    total_females = church_members.filter(gender='Female').count()

    # Get distinct communities and zones for dropdowns
    communities = Community.objects.all()
    zones = Zone.objects.all()

    context = {
        'church_members': church_members,
        'total_members': total_members,
        'total_males': total_males,
        'total_females': total_females,
        'communities': communities,
        'zones': zones,
        'name_query': name_query,
        'gender_query': gender_query,
        'community_query': community_query,
        'zone_query': zone_query,
    }

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages

from members.models import ChurchMember
from .utils import get_membership_distribution_analysis  # <-- Import the analysis function

# ✅ Helper Function: Restrict Access to Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

@login_required(login_url='login')
@user_passes_test(is_admin_or_superuser, login_url='login')
def members_home(request):
    """
    Members Home Page:
    - Displays total active, inactive, and pending members in summary boxes.
    - Fetches membership distribution data for the graphs (communities, zones, apostolic movements).
    - Only accessible to Admins and Superusers.
    """
    # Calculate total active, inactive, and pending members
    total_active_members = ChurchMember.objects.filter(status='Active').count()
    total_inactive_members = ChurchMember.objects.filter(status='Inactive').count()
    pending_members_count = ChurchMember.objects.filter(status='Pending').count()

    # Fetch membership distribution data
    membership_distribution_data = get_membership_distribution_analysis()

    # Render the members_home template, passing the summary counts and graph data
    return render(request, 'members/members_home.html', {
        'total_active_members': total_active_members,
        'total_inactive_members': total_inactive_members,
        'pending_members_count': pending_members_count,
        'membership_distribution_data': membership_distribution_data
    })

# 🚫 Delete Church Member (Restricted to Admins/Superusers)
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def delete_church_member(request, pk):
    """
    View to confirm and delete a specific ChurchMember.
    Only accessible to Admins and Superusers.
    """
    church_member = get_object_or_404(ChurchMember, pk=pk)

    if request.method == 'POST':
        church_member.delete()
        messages.success(request, f"✅ Church member '{church_member.full_name}' deleted successfully!")
        return redirect('church_member_list')

    return render(request, 'members/confirm_delete_church_member.html', {
        'church_member': church_member,
    })


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import ChurchMember
from .forms import UpdateChurchMemberForm

def validate_member_data(church_member):
    """
    Validates the logical consistency of church member data.
    - First Communion requires Baptism.
    - Confirmation requires First Communion and Baptism.
    - Marriage requires Confirmation, First Communion, and Baptism.
    - Marital Status cannot be 'Married' if the member is not actually married.
    """
    errors = []

    # ❌ A member cannot receive First Communion without being baptized
    if church_member.has_received_first_communion and not church_member.is_baptised:
        errors.append("A member cannot receive First Communion without being baptized.")

    # ❌ A member cannot be confirmed without First Communion & Baptism
    if church_member.is_confirmed and (not church_member.has_received_first_communion or not church_member.is_baptised):
        errors.append("A member cannot be confirmed without First Communion and Baptism.")

    # ❌ A member cannot be married without Confirmation, First Communion, and Baptism
    if church_member.is_married and (not church_member.is_confirmed or not church_member.has_received_first_communion or not church_member.is_baptised):
        errors.append("A member cannot be married without being confirmed, receiving First Communion, and being baptized.")

    # ❌ Marital Status cannot be "Married" unless the member is actually married
    if church_member.marital_status == "Married" and not church_member.is_married:
        errors.append("Marital Status cannot be 'Married' if the member is not marked as married.")

    if errors:
        raise ValidationError(errors)

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import ChurchMember
from .forms import UpdateChurchMemberForm, ChurchMemberPassportForm

# ✅ Helper function to allow only Admins and Superusers
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')

# 🚀 Update Church Member (Restricted to Admins/Superusers)
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def update_church_member(request, pk):
    """
    View for updating an existing church member, including document uploads.
    Only accessible to Admins and Superusers.
    """
    church_member = get_object_or_404(ChurchMember, pk=pk)

    if request.method == 'POST':
        form = UpdateChurchMemberForm(request.POST, request.FILES, instance=church_member)

        if form.is_valid():
            try:
                # Save the form; model's clean() will handle validation
                church_member = form.save()

                messages.success(request, '✅ Church member updated successfully!')
                return redirect('church_member_detail', pk=church_member.pk)  # Redirect to details page

            except ValidationError as e:
                # Display validation errors from the model
                for msg in e.messages:
                    messages.error(request, msg)

        else:
            messages.error(request, '❌ Failed to update the church member. Please correct the errors below.')

    else:
        form = UpdateChurchMemberForm(instance=church_member)

    return render(request, 'members/update_church_member.html', {
        'form': form,
        'church_member': church_member,
    })

# 🚀 Upload Passport (Restricted to Admins/Superusers)
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def upload_passport(request, pk):
    """
    View for uploading or updating a church member's passport.
    Only accessible to Admins and Superusers.
    """
    member = get_object_or_404(ChurchMember, pk=pk)

    if request.method == 'POST':
        form = ChurchMemberPassportForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Passport uploaded successfully!')
            return redirect('church_member_list')  # Redirect to the list of members
        else:
            messages.error(request, '❌ Failed to upload passport. Please try again.')
    else:
        form = ChurchMemberPassportForm(instance=member)

    return render(request, 'members/upload_passport.html', {'form': form, 'member': member})

from django.shortcuts import render, get_object_or_404
from django.utils.timezone import localtime, now
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import ChurchMember
from datetime import date


def is_admin_or_superuser(user):
    """
    Check if the user is a superuser or has the 'ADMIN' user_type.
    """
    return user.is_superuser or user.user_type == 'ADMIN'


def calculate_age(date_of_birth):
    """
    Calculate the age of a ChurchMember based on their date of birth.
    """
    if date_of_birth:
        today = date.today()
        age = today.year - date_of_birth.year - (
            (today.month, today.day) < (date_of_birth.month, date_of_birth.day)
        )
        return f"{age} years old"
    return "----"  # Placeholder for missing DOB


def calculate_since_created(date_created):
    """
    Calculate the time since the member's record was created.
    Returns a human-readable string.
    """
    current_time = now()
    delta = current_time - date_created

    if delta.days < 1:
        if delta.seconds < 60:
            return "Just now"
        elif delta.seconds < 3600:
            return f"{delta.seconds // 60} minute(s) ago"
        else:
            return f"{delta.seconds // 3600} hour(s) ago"
    elif delta.days == 1:
        return "1 day ago"
    elif delta.days < 7:
        return f"{delta.days} day(s) ago"
    elif delta.days < 30:
        weeks = delta.days // 7
        return f"{weeks} week(s) ago"
    elif delta.days < 365:
        months = delta.days // 30
        return f"{months} month(s) ago"
    else:
        years = delta.days // 365
        return f"{years} year(s) ago"


from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils.timezone import localtime
from .models import ChurchMember
from settings.models import ApostolicMovement  # Import ApostolicMovement

@login_required(login_url='/accounts/login/')
@user_passes_test(is_admin_or_superuser, login_url='/accounts/login/')
def church_member_detail(request, pk):
    """
    View to retrieve and display all details of a specific ChurchMember with uploaded documents.
    """
    church_member = get_object_or_404(ChurchMember, pk=pk)

    # Calculate "since created" time
    since_created = calculate_since_created(church_member.date_created)

    # Convert boolean fields to emojis
    def format_boolean(value):
        return "✅" if value else "❌"

    # Collect all available uploaded documents with corresponding emojis
    documents = {
        "📜 Baptism Certificate": church_member.baptism_certificate.url if church_member.baptism_certificate else None,
        "🍞 First Communion Certificate": church_member.communion_certificate.url if church_member.communion_certificate else None,
        "🕊️ Confirmation Certificate": church_member.confirmation_certificate.url if church_member.confirmation_certificate else None,
        "💍 Marriage Certificate": church_member.marriage_certificate.url if church_member.marriage_certificate else None,
    }

    # Prepare details
    details = {
        "👤 Full Name": church_member.full_name,
        "🆔 Member ID": church_member.member_id,
        "🎂 Date of Birth": church_member.date_of_birth.strftime('%d %B, %Y') if church_member.date_of_birth else "----",
        "🔢 Age": calculate_age(church_member.date_of_birth),
        "⚥ Gender": church_member.gender,
        "📞 Phone Number": church_member.phone_number,
        "📧 Email": church_member.email or "----",
        "🏠 Address": church_member.address or "----",
        "🏘️ Community": f"{church_member.community.name} ({church_member.community.zone.name})"
                        if church_member.community else "----",
        "🔘 Status": f"✅ Active" if church_member.status == "Active" else "❌ Inactive",
        "📅 Date Created": f"{localtime(church_member.date_created).strftime('%d %B, %Y %I:%M %p')} ({since_created})",

        # Sacramental Information
        "🌊 Baptized": format_boolean(church_member.is_baptised),
        "🗓️ Date of Baptism": church_member.date_of_baptism.strftime('%d %B, %Y') if church_member.date_of_baptism else "----",
        "🍞 First Communion": format_boolean(church_member.has_received_first_communion),
        "🗓️ Date of Communion": church_member.date_of_communion.strftime('%d %B, %Y') if church_member.date_of_communion else "----",
        "🕊️ Confirmed": format_boolean(church_member.is_confirmed),
        "🗓️ Date of Confirmation": church_member.date_confirmed.strftime('%d %B, %Y') if church_member.date_confirmed else "----",

        # Marriage Information
        "💍 Marital Status": church_member.marital_status or "----",
        "❤️ Spouse Name": church_member.spouse_name or "----",
        "👶 Number of Children": church_member.number_of_children or "----",
        "🗓️ Date of Marriage": church_member.date_of_marriage.strftime('%d %B, %Y') if church_member.date_of_marriage else "----",

        # Additional Information
        "💼 Job": church_member.job or "----",
        "🎨 Talent": church_member.talent or "----",
        "🙏 Services": church_member.services or "----",
        "📛 Emergency Contact Name": church_member.emergency_contact_name or "----",
        "📞 Emergency Contact Phone": church_member.emergency_contact_phone or "----",
        "♿ Disability": church_member.disability or "----",
        "🌟 Special Interests": church_member.special_interests or "----",

        # Apostolic Movement Information
        "🕊️ Apostolic Movement": church_member.apostolic_movement.name if church_member.apostolic_movement else "----",
        "👑 Is Leader of Movement?": format_boolean(church_member.is_the_member_a_leader_of_the_movement),
    }

    return render(request, 'members/church_member_detail.html', {
        'church_member': church_member,
        'details': details,
        'documents': documents
    })


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import ChurchMemberRegistrationForm
from .models import ChurchMember
from django.urls import reverse

def register_church_member(request):
    if request.method == 'POST':
        form = ChurchMemberRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            member = form.save(commit=False)
            member.status = 'Pending'  # Set status to Pending
            member.save()
            messages.success(request, 'Registration successful! Please wait for admin approval.')
            return redirect('congratulations', member_id=member.id)
    else:
        form = ChurchMemberRegistrationForm()
    return render(request, 'members/register_church_member.html', {'form': form})

def congratulations(request, member_id):
    member = get_object_or_404(ChurchMember, id=member_id)
    return render(request, 'members/congratulations.html', {'member': member})

def agree_to_terms(request, member_id):
    if request.method == 'POST':
        member = get_object_or_404(ChurchMember, id=member_id)
        member.agreed_to_terms = True
        member.save()
        messages.success(request, 'You have agreed to the terms and conditions.')
        return redirect('view_member_details', member_id=member.id)
    return redirect('congratulations', member_id=member_id)

def view_member_details(request, member_id):
    member = get_object_or_404(ChurchMember, id=member_id)
    return render(request, 'members/view_member_details.html', {'member': member})


from django.http import JsonResponse


@login_required
def pending_church_members(request):
    pending_members = ChurchMember.objects.filter(status='Pending')
    return render(request, 'members/pending_church_members.html', {'pending_members': pending_members})

@login_required
def approve_church_member(request, pk):
    if request.method == 'POST':
        member = get_object_or_404(ChurchMember, pk=pk)
        member.status = 'Active'
        member.agreed_to_terms = True
        member.save()

        # Construct the congratulatory message with links
        message = (
            "Congratulation, you have been approved to be a valid member of Parish Mkwawa Church Management Application. "
            f"Your membership ID is {member.member_id}. You can use it to request an account and start using the application. "
            "You can press this link to request an account https://parishmkwawa.com/accounts/request-account/. "
            "Visit the system via https://parishmkwawa.com."
            "Welcome to the world of Technology, God be with you."
        )

        # Send SMS to the member's phone number
        sms_response = send_sms(member.phone_number, message, member)

        if 'error' in sms_response:
            print(f"⚠️ SMS sending failed: {sms_response['error']}")
        else:
            print(f"✅ SMS sent successfully with Request ID: {sms_response['request_id']}")

        return JsonResponse({'success': True, 'status': member.status, 'agreed_to_terms': member.agreed_to_terms})
    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=400)