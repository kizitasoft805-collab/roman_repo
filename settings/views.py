# settings/views.py

from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import YearForm
from django.contrib.auth.decorators import login_required, user_passes_test

# ✅ Access Control: Only Admins & Superusers Allowed
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')


# 📅 **Create Year (Admin/Superuser Only)**
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def create_year(request):
    """
    View for creating a Year instance.
    Ensures only one year is set as current.
    Only accessible by Admins and Superusers.
    """
    print("🔍 Accessing Create Year View")

    if request.method == 'POST':
        print("📥 Received POST request to create a new year")
        form = YearForm(request.POST)

        if form.is_valid():
            # ✅ Ensure only one year is set as current
            if form.cleaned_data.get('is_current'):
                print("⚠️ Setting this year as current. Unsetting others...")
                from .models import Year
                Year.objects.filter(is_current=True).update(is_current=False)  # Unset all other current years

            form.save()
            print("✅ Year created successfully!")

            messages.success(request, "🎉 Year created successfully!")
            return redirect('year_list')  # Redirect to the year list page
        else:
            print("❌ Form validation failed:", form.errors)
            messages.error(request, "❌ Failed to create year. Please correct the errors.")
    else:
        print("🗒️ Displaying empty form for new year creation")
        form = YearForm()

    return render(request, 'settings/create_year.html', {'form': form})

# settings/views.py

from django.shortcuts import render
from django.utils.timezone import now
from datetime import timedelta
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Year

# ✅ Access Control: Only Admins & Superusers Allowed
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')


# ⏱️ **Calculate Time Since Creation**
def calculate_time_since(created_at):
    """
    Calculates how much time has passed since a year was created.
    Returns a human-readable time format.
    """
    delta = now() - created_at

    if delta < timedelta(minutes=1):
        return "Just now"
    elif delta < timedelta(hours=1):
        minutes = delta.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    elif delta < timedelta(days=1):
        hours = delta.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif delta < timedelta(weeks=1):
        days = delta.days
        return f"{days} day{'s' if days > 1 else ''} ago"
    elif delta < timedelta(days=30):
        weeks = delta.days // 7
        return f"{weeks} week{'s' if weeks > 1 else ''} ago"
    elif delta < timedelta(days=365):
        months = delta.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    else:
        years = delta.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"


# 📋 **List Years (Admin/Superuser Only)**
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def year_list(request):
    """
    View for listing all the years.
    Accessible only by Admins and Superusers.
    """
    print("📅 Accessing Year List View")

    try:
        years = Year.objects.all().order_by('year')  # Sort years in ascending order
        print(f"✅ Retrieved {years.count()} years from the database")

        # Add calculated time since creation
        for year in years:
            year.time_since_created = calculate_time_since(year.date_created)

    except Exception as e:
        print(f"❌ Error retrieving years: {e}")
        messages.error(request, "⚠️ Failed to load years. Please try again later.")
        years = []

    return render(request, 'settings/year_list.html', {'years': years})

# settings/views.py

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Year
from .forms import YearForm


# ✅ Access Control: Only Admins & Superusers Allowed
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')


# ✏️ **Update Year (Admin/Superuser Only)**
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def update_year(request, pk):
    """
    View for updating a year.
    Accessible only by Admins and Superusers.
    """
    print(f"📋 Accessing Update Year View for Year ID: {pk}")

    year = get_object_or_404(Year, pk=pk)

    if request.method == 'POST':
        form = YearForm(request.POST, instance=year)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Year updated successfully!")
            print(f"✅ Year {year.year} updated successfully!")
            return redirect('year_list')
        else:
            messages.error(request, "⚠️ Failed to update year. Please correct the errors.")
            print(f"❌ Form errors: {form.errors}")
    else:
        form = YearForm(instance=year)

    return render(request, 'settings/update_year.html', {'form': form, 'year': year})


# 🗑️ **Delete Year (Admin/Superuser Only)**
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def delete_year(request, pk):
    """
    View for confirming and deleting a year.
    Accessible only by Admins and Superusers.
    """
    print(f"🗑️ Accessing Delete Year View for Year ID: {pk}")

    year = get_object_or_404(Year, pk=pk)

    if request.method == 'POST':
        try:
            # ❌ Prevent deletion of the current year
            if year.is_current:
                raise ValidationError("⚠️ You cannot delete the current year.")

            # ✅ Delete the year if it's not current
            year.delete()
            messages.success(request, "✅ Year deleted successfully!")
            print(f"✅ Year {year.year} deleted successfully!")

        except ValidationError as e:
            messages.error(request, str(e))
            print(f"❌ Error: {e}")

        return redirect('year_list')

    return render(request, 'settings/confirm_delete_year.html', {'year': year})

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages

from .models import Year, Zone, Community, ApostolicMovement
from .forms import ZoneForm
from .utils import get_settings_distribution_analysis  # Utility for bar chart data


def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')


@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def settings_home(request):
    """
    View to render the Settings Home Page.
    Accessible only by Admins and Superusers.
    """
    print(f"⚙️ Accessing Settings Home by {request.user.username}")

    # Get counts for each item
    years_count = Year.objects.count()
    zones_count = Zone.objects.count()
    communities_count = Community.objects.count()
    movements_count = ApostolicMovement.objects.count()

    # Get settings distribution data for the bar chart
    settings_distribution_data = get_settings_distribution_analysis()

    context = {
        "settings_distribution_data": settings_distribution_data,
        "years_count": years_count,
        "zones_count": zones_count,
        "communities_count": communities_count,
        "movements_count": movements_count,
    }
    return render(request, "settings/settings_home.html", context)

# 📍 **Create or Update Zone (Admin/Superuser Only)**
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def create_or_update_zone(request, zone_id=None):
    """
    View for creating or updating a church zone (Kanda).
    Accessible only by Admins and Superusers.
    """
    action = "Update" if zone_id else "Create"
    print(f"📍 {action} Zone View Accessed by {request.user.username}")

    # Retrieve the zone if updating
    zone = get_object_or_404(Zone, id=zone_id) if zone_id else None

    if request.method == "POST":
        form = ZoneForm(request.POST, instance=zone)
        if form.is_valid():
            form.save()

            if zone:
                messages.success(request, "✅ Zone updated successfully!")
                print(f"✅ Zone '{zone.name}' updated successfully.")
            else:
                messages.success(request, "✅ Zone created successfully!")
                print("✅ New zone created successfully.")

            return redirect("zone_list")  # Redirect to the list of zones
        else:
            messages.error(request, "⚠️ Failed to save zone. Please correct the errors.")
            print(f"❌ Form errors: {form.errors}")

    else:
        form = ZoneForm(instance=zone)

    return render(request, "settings/create_update_zone.html", {"form": form, "zone": zone})

from django.shortcuts import render
from django.db.models import Count, Q
from datetime import datetime, timezone
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Zone

# ✅ Access Control: Only Admins & Superusers Allowed
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')


# ⏱️ **Time Since Calculation Helper**
def time_since(dt):
    """
    Calculate time since a given datetime.
    """
    now = datetime.now(timezone.utc)
    delta = now - dt

    if delta.days > 365:
        years = delta.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif delta.days > 30:
        months = delta.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif delta.days > 0:
        return f"{delta.days} day{'s' if delta.days > 1 else ''} ago"
    elif delta.seconds > 3600:
        hours = delta.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif delta.seconds > 60:
        minutes = delta.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "Just now"


# 📍 **Zone List View (Admin/Superuser Only)**
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def zone_list(request):
    """
    View for listing all the zones (Kanda) with:
    - Total communities in each zone
    - Total number of zones (filtered total)
    - Search by zone ID or name
    """
    print(f"📍 Zone List accessed by {request.user.username}")

    search_query = request.GET.get("search_zone", "").strip()

    # Filter zones by name or ID
    zones = Zone.objects.annotate(total_communities=Count('communities')).order_by('-date_created')

    if search_query:
        zones = zones.filter(Q(name__icontains=search_query) | Q(zone_id__icontains=search_query))
        print(f"🔍 Search query: '{search_query}' | Results found: {zones.count()}")

    total_zones = zones.count()  # Filtered total number of zones
    print(f"✅ Total Zones Displayed: {total_zones}")

    # Add time since created and updated
    for zone in zones:
        zone.time_since_created = time_since(zone.date_created)
        zone.time_since_updated = time_since(zone.date_updated)

    return render(request, 'settings/zone_list.html', {
        'zones': zones,
        'total_zones': total_zones,
        'search_query': search_query
    })


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Zone

# ✅ Access Control: Only Admins & Superusers Allowed
def is_admin_or_superuser(user):
    return user.is_authenticated and (user.is_superuser or user.user_type == 'ADMIN')


# 🚨 **Delete Zone View (Admin/Superuser Only)**
@login_required
@user_passes_test(is_admin_or_superuser, login_url='login')
def delete_zone(request, zone_id):
    """
    View for deleting a Zone after user confirmation.
    Only accessible to Admins and Superusers.
    """
    zone = get_object_or_404(Zone, id=zone_id)
    print(f"🗑️ Deletion Requested for Zone: {zone.name} (ID: {zone.id}) by {request.user.username}")

    if request.method == "POST":
        zone_name = zone.name  # Store for confirmation message
        zone.delete()

        messages.success(request, f"✅ Zone '{zone_name}' deleted successfully.")
        print(f"✅ Zone '{zone_name}' deleted by {request.user.username}")
        return redirect("zone_list")  # Redirect to the zone list after deletion

    print(f"⚠️ Confirmation required for deleting Zone: {zone.name}")
    return render(request, "settings/delete_zone.html", {"zone": zone})

from django.shortcuts import render, get_object_or_404
from django.utils.timezone import now
from django.contrib.auth.decorators import login_required
from datetime import timedelta
from .models import Zone
from accounts.decorators import admin_required

# ✅ Helper Function: Calculate Time Since Creation/Update
def time_since(date):
    """
    Helper function to calculate time since creation or update.
    """
    if not date:
        return "Unknown"

    delta = now() - date
    days = delta.days
    seconds = delta.total_seconds()

    if days > 365:
        return f"{days // 365} years ago"
    elif days > 30:
        return f"{days // 30} months ago"
    elif days > 0:
        return f"{days} days ago"
    elif seconds > 3600:
        return f"{int(seconds // 3600)} hours ago"
    elif seconds > 60:
        return f"{int(seconds // 60)} minutes ago"
    else:
        return "Just now"


# 🚀 **Secure Zone Detail View**
@login_required
@admin_required
def zone_detail(request, pk):
    """
    View for displaying the details of a specific Zone (Kanda).
    Accessible only to authenticated users.
    """
    print(f"🔍 Zone Details Requested for Zone ID: {pk} by {request.user.username}")

    # Fetch the Zone or raise a 404 if not found
    zone = get_object_or_404(Zone, pk=pk)

    # Add time since created/updated
    zone.time_since_created = time_since(zone.date_created)
    zone.time_since_updated = time_since(zone.date_updated)

    print(f"✅ Zone '{zone.name}' details retrieved successfully.")

    return render(request, "settings/zone_detail.html", {"zone": zone})

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Community
from .forms import CommunityForm

@login_required
@admin_required
def create_update_community(request, community_id=None):
    """
    View to create or update a community (Jumuiya).
    - **Create Mode:** No community_id provided.
    - **Update Mode:** community_id is provided to fetch and update an existing community.
    """
    if community_id:
        print(f"✏️ Editing Community ID: {community_id}")
        community = get_object_or_404(Community, pk=community_id)
    else:
        print("➕ Creating a new Community")
        community = None

    if request.method == "POST":
        print("📤 Received POST request")
        form = CommunityForm(request.POST, instance=community)
        if form.is_valid():
            form.save()
            if community:
                messages.success(request, "✅ Community updated successfully!")
            else:
                messages.success(request, "✅ Community created successfully!")
            return redirect("community_list")
        else:
            print(f"❌ Form errors: {form.errors}")
            messages.error(request, "⚠️ Failed to save the community. Please check the form.")
    else:
        form = CommunityForm(instance=community)

    return render(request, "settings/create_update_community.html", {"form": form, "community": community})

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Community

@login_required
@admin_required
def delete_community(request, community_id):
    """
    View to delete a community after user confirmation.
    """
    print(f"🗑️ Attempting to delete Community ID: {community_id}")
    community = get_object_or_404(Community, id=community_id)

    if request.method == "POST":
        community.delete()
        print(f"✅ Community '{community.name}' deleted successfully.")
        messages.success(request, f"✅ The community '{community.name}' has been deleted successfully.")
        return redirect("community_list")

    return render(request, "settings/delete_community.html", {"community": community})

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Community, Zone
from datetime import datetime, timezone
from django.db.models import Q

def calculate_time_since(date):
    """ 
    Returns a human-readable time difference since the given date. 
    """
    if not date:
        return "N/A"

    now = datetime.now(timezone.utc)
    diff = now - date

    days = diff.days
    seconds = diff.seconds
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60

    if days > 0:
        return f"{days} days ago"
    elif hours > 0:
        return f"{hours} hours ago"
    elif minutes > 0:
        return f"{minutes} minutes ago"
    else:
        return "Just now"

@login_required
@admin_required  # 🚀 Authentication Required
def community_list(request):
    """
    View to display a list of communities grouped by their respective zones.

    🔍 Features:
    - Total number of communities in the church.
    - Total number of communities per zone.
    - Search by zone ID or Name.
    - Search by community ID or Name.
    """

    print("📥 Processing community list request")

    # 🌐 Get search parameters from request
    search_zone = request.GET.get("search_zone", "").strip()
    search_community = request.GET.get("search_community", "").strip()

    print(f"🔍 Search - Zone: {search_zone}, Community: {search_community}")

    # 🗂️ Filter zones by ID or Name
    zones = Zone.objects.all().order_by("name")
    if search_zone:
        zones = zones.filter(Q(name__icontains=search_zone) | Q(zone_id__icontains=search_zone))
        print(f"✅ Zones after filter: {zones.count()}")

    zone_communities = {}
    zones_without_communities = []
    total_communities = 0  # ✅ Overall total communities in the church

    for zone in zones:
        print(f"🏠 Processing Zone: {zone.name}")

        # 🏘️ Get communities filtered by ID or Name
        communities = Community.objects.filter(zone=zone).order_by('-date_created')
        if search_community:
            communities = communities.filter(Q(name__icontains=search_community) | Q(community_id__icontains=search_community))
            print(f"✅ Communities after filter: {communities.count()}")

        community_count = communities.count()
        total_communities += community_count  # Add to total count

        if community_count > 0:
            for community in communities:
                community.time_since_created = calculate_time_since(community.date_created)
                community.time_since_updated = calculate_time_since(community.date_updated)

            zone_communities[zone] = {
                "communities": communities,
                "total": community_count
            }
        else:
            zones_without_communities.append(zone.name)

    print(f"📊 Total Communities: {total_communities}")
    print(f"🚫 Zones without Communities: {len(zones_without_communities)}")

    return render(request, "settings/community_list.html", {
        "zone_communities": zone_communities,
        "zones_without_communities": zones_without_communities,
        "total_communities": total_communities,
        "search_zone": search_zone,
        "search_community": search_community
    })

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Community
from datetime import datetime, timezone

def calculate_time_since(date):
    """ 
    Returns human-readable time difference since the given date 
    """
    if not date:
        return "N/A"
    
    now = datetime.now(timezone.utc)
    diff = now - date

    days = diff.days
    seconds = diff.seconds
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60

    if days > 0:
        return f"{days} days ago"
    elif hours > 0:
        return f"{hours} hours ago"
    elif minutes > 0:
        return f"{minutes} minutes ago"
    else:
        return "Just now"

@login_required
@admin_required  # 🚀 Authentication Required
def community_detail(request, community_id):
    """
    View to display details of a single community (Jumuiya).
    
    📋 Features:
    - Displays time since the community was created & updated.
    - Secured access for authenticated users only.
    """
    print(f"🔍 Fetching details for Community ID: {community_id}")

    # 🗂️ Fetch community or raise 404 if not found
    community = get_object_or_404(Community, pk=community_id)

    # ⏱️ Calculate time since created & updated
    community.time_since_created = calculate_time_since(community.date_created)
    community.time_since_updated = calculate_time_since(community.date_updated)

    print(f"✅ Retrieved community: {community.name}")
    print(f"⏳ Created: {community.time_since_created}, Updated: {community.time_since_updated}")

    return render(request, "settings/community_detail.html", {"community": community})

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import ChurchLocation
from .forms import ChurchLocationForm

@login_required(login_url='login')
@admin_required  # 🔒 Requires authentication
def set_church_location(request):
    """
    🚀 Allows setting the church location manually or via OpenStreetMap.
    - Secured with login requirement.
    - Updates or creates the location record.
    - Only one active location at a time.
    """
    print("📍 Accessing Church Location Setup")

    # Retrieve existing location or create a new instance
    location = ChurchLocation.objects.first()
    form = ChurchLocationForm(instance=location)

    if request.method == "POST":
        print("📥 Processing POST request to save church location")
        form = ChurchLocationForm(request.POST, instance=location)
        if form.is_valid():
            church_location = form.save(commit=False)

            # Deactivate all other locations (if any)
            ChurchLocation.objects.update(is_active=False)
            
            # Set the new location as active
            church_location.is_active = True
            church_location.save()

            messages.success(request, "✅ Church location saved successfully!")
            print("✅ Church location updated and set as active")
            return redirect("location_list")
        else:
            messages.error(request, "❌ Failed to save the location. Please correct the errors.")
            print("❌ Validation errors:", form.errors)

    return render(request, "settings/set_church_location.html", {"form": form, "location": location})

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import ChurchLocation

@login_required
@admin_required  # 🔒 Requires authentication
def location_list(request):
    """
    🗺️ Displays a full-screen OpenStreetMap with the active church location.
    - Shows the most recently set active location.
    - Secured with login requirement.
    """
    print("🌍 Loading Church Location Map...")

    # Retrieve the active church location
    active_location = ChurchLocation.objects.filter(is_active=True).first()

    if active_location:
        print(f"✅ Active Location Found: ({active_location.latitude}, {active_location.longitude})")
    else:
        print("⚠️ No active church location found!")

    return render(request, "settings/location_map.html", {"active_location": active_location})

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import ChurchLocation

@login_required
@admin_required  # 🔒 Requires authentication
def update_church_location(request):
    """
    🚀 Updates the church location using OpenStreetMap.
    - Displays the current location and allows selecting a new one.
    - Handles both updates and creation of a new location if none exists.
    """
    print("📍 Accessing Church Location Update Page")

    # Fetch the currently active church location
    church_location = ChurchLocation.objects.filter(is_active=True).first()

    if request.method == "POST":
        print("📥 Received POST request to update location")

        # Get new latitude and longitude from form submission
        new_latitude = request.POST.get("latitude")
        new_longitude = request.POST.get("longitude")

        # Validate inputs
        if new_latitude and new_longitude:
            # Deactivate all existing locations
            ChurchLocation.objects.update(is_active=False)

            if church_location:
                print(f"🔄 Updating existing location: {church_location.name}")
                church_location.latitude = new_latitude
                church_location.longitude = new_longitude
                church_location.is_active = True
                church_location.save()
            else:
                print("➕ Creating a new church location")
                ChurchLocation.objects.create(latitude=new_latitude, longitude=new_longitude, is_active=True)

            messages.success(request, "✅ Church location updated successfully!")
            return redirect("location_list")

        else:
            messages.error(request, "❌ Both latitude and longitude are required.")
            print("❌ Missing latitude or longitude")

    context = {
        "church_location": church_location,
    }
    return render(request, "settings/update_location.html", context)

from django.shortcuts import render
from django.http import Http404
from django.contrib.auth.decorators import login_required
from .models import ChurchLocation

@login_required
@admin_required  # 🔒 Requires authentication
def view_church_location(request):
    """
    🗺️ Displays a full-screen OpenStreetMap with the active church location.
    - Retrieves the active location from the database.
    - Returns a 404 error if no active location is found.
    """
    print("🌍 Loading Church Location Map...")

    # Get the active church location
    active_location = ChurchLocation.objects.filter(is_active=True).first()

    if not active_location:
        print("⚠️ No active church location found!")
        raise Http404("No active church location found.")

    print(f"✅ Active Location: {active_location.latitude}, {active_location.longitude}")
    return render(request, "settings/view_church_location.html", {"active_location": active_location})

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import ChurchLocation

@login_required
@admin_required  # 🔒 Requires authentication
def delete_church_location(request):
    """
    🗑️ Deletes the existing church location if it exists.
    - Prompts for confirmation before deletion.
    - Provides feedback upon successful deletion or errors.
    """
    print("📍 Attempting to delete church location...")

    # Fetch the first saved church location
    church_location = ChurchLocation.objects.first()

    if not church_location:
        messages.error(request, "⚠️ No church location found to delete.")
        print("❌ No church location exists.")
        return redirect("view_church_location")  # Redirect to map view if no location exists

    if request.method == "POST":
        print(f"🗑️ Deleting Church Location: {church_location.latitude}, {church_location.longitude}")
        church_location.delete()
        messages.success(request, "✅ Church location has been deleted successfully.")
        return redirect("view_church_location")  # Redirect after successful deletion

    return render(request, "settings/delete_church_location.html", {"church_location": church_location})

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import ApostolicMovementForm

@login_required
@admin_required  # 🔒 Requires authentication
def create_apostolic_movement(request):
    """
    ✝️ View to create a new Apostolic Movement.
    - Handles form submission for new movements.
    - Displays success or error messages for user feedback.
    """
    print("✝️ Accessing Apostolic Movement Creation Page")

    if request.method == 'POST':
        print("📥 Received POST request for creating Apostolic Movement")
        form = ApostolicMovementForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "✅ Apostolic Movement created successfully!")
            print("✅ Apostolic Movement saved successfully.")
            return redirect('apostolic_movement_list')  # Redirect after successful creation
        else:
            messages.error(request, "❌ Failed to create Apostolic Movement. Please correct the errors.")
            print("❌ Form validation failed:", form.errors)

    else:
        form = ApostolicMovementForm()
        print("🖥 Rendering empty Apostolic Movement form")

    return render(request, 'settings/create_apostolic_movement.html', {'form': form})

from django.shortcuts import render
from django.utils.timezone import now
from django.contrib.auth.decorators import login_required
from .models import ApostolicMovement 
from members.models import ChurchMember

@login_required
@admin_required  # 🔒 Requires authentication
def apostolic_movement_list(request):
    """
    ✝️ Retrieves all apostolic movements with:
    - Years since establishment
    - Total number of members per movement
    - Ordered by creation date (most recent first)
    """
    print("🔍 Fetching Apostolic Movements...")

    current_year = now().year
    movements = ApostolicMovement.objects.all().order_by('-date_created')

    for movement in movements:
        # Calculate years since establishment
        movement.years_since = current_year - movement.established_date.year
        print(f"📅 {movement.name} established {movement.years_since} years ago.")

        # Count total members for the movement
        movement.total_members = ChurchMember.objects.filter(apostolic_movement=movement).count()
        print(f"👥 Total Members in {movement.name}: {movement.total_members}")

    return render(request, 'settings/apostolic_movement_list.html', {'movements': movements})


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import ApostolicMovement
from .forms import ApostolicMovementForm

@login_required
@admin_required  # 🔒 Requires authentication
def update_apostolic_movement(request, movement_id):
    """
    ✏️ View to update an existing Apostolic Movement.
    - Allows editing movement details.
    - Displays success or error messages for feedback.
    """
    print(f"🔍 Fetching Apostolic Movement ID: {movement_id}")
    movement = get_object_or_404(ApostolicMovement, id=movement_id)

    if request.method == 'POST':
        print("📥 Received POST request to update movement.")
        form = ApostolicMovementForm(request.POST, instance=movement)

        if form.is_valid():
            form.save()
            messages.success(request, "✅ Apostolic Movement updated successfully!")
            print(f"✅ {movement.name} updated successfully.")
            return redirect('apostolic_movement_list')  # Redirect after update
        else:
            messages.error(request, "❌ Failed to update. Please correct the errors.")
            print("❌ Form validation failed:", form.errors)

    else:
        form = ApostolicMovementForm(instance=movement)
        print("🖥 Rendering form for Apostolic Movement update.")

    return render(request, 'settings/create_apostolic_movement.html', {
        'form': form,
        'is_update': True,  # 🚩 Template flag to differentiate between create and update
        'movement': movement
    })

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import ApostolicMovement

@login_required
@admin_required  # 🔒 Requires authentication
def delete_apostolic_movement(request, movement_id):
    """
    🗑️ View to delete an Apostolic Movement after user confirmation.

    - **Secure Deletion:** Ensures only authenticated users can delete.
    - **Confirmation Step:** Prevents accidental deletion.
    - **Feedback:** Provides success or error messages to the user.
    """
    print(f"🔍 Fetching Apostolic Movement ID: {movement_id}")
    movement = get_object_or_404(ApostolicMovement, id=movement_id)

    if request.method == 'POST':
        print(f"⚠️ Deleting Apostolic Movement: {movement.name}")
        movement.delete()
        messages.success(request, f"✅ Apostolic Movement '{movement.name}' deleted successfully!")
        print(f"✅ {movement.name} has been deleted.")
        return redirect('apostolic_movement_list')  # Redirect after deletion

    print("🖥 Rendering deletion confirmation form.")
    return render(request, 'settings/delete_apostolic_movement.html', {
        'movement': movement
    })
