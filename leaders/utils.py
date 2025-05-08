import json
from django.db.models import Count
from leaders.models import Leader
from settings.models import Community, Zone

def get_leaders_distribution_trend():
    """
    Fetches the count of leaders per community and per zone.
    Returns JSON data for visualization with Chart.js (Two-Line Chart).
    Also determines the communities and zones with the highest and lowest number of leaders.
    """

    # Get total leaders per community
    leaders_by_community = (
        Leader.objects.values("church_member__community__name")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    # Get total leaders per zone
    leaders_by_zone = (
        Leader.objects.values("church_member__community__zone__name")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    # Filter out communities and zones with no leaders
    community_labels = [entry["church_member__community__name"] for entry in leaders_by_community if entry["church_member__community__name"]]
    community_counts = [entry["count"] for entry in leaders_by_community if entry["church_member__community__name"]]

    zone_labels = [entry["church_member__community__zone__name"] for entry in leaders_by_zone if entry["church_member__community__zone__name"]]
    zone_counts = [entry["count"] for entry in leaders_by_zone if entry["church_member__community__zone__name"]]

    # Identify the communities with the most and least leaders
    largest_community = community_labels[0] if community_labels else "N/A"
    smallest_community = community_labels[-1] if community_labels else "N/A"

    # Identify the zones with the most and least leaders
    largest_zone = zone_labels[0] if zone_labels else "N/A"
    smallest_zone = zone_labels[-1] if zone_labels else "N/A"

    # Generate an analysis message
    analysis = (
        f"The church has leaders distributed across **various communities and zones**. "
        f"The highest number of leaders is observed in **{largest_community}**, "
        f"while **{smallest_community}** has the fewest leaders. "
        f"Similarly, the zone with the most leaders is **{largest_zone}**, "
        f"while **{smallest_zone}** has the least leaders."
    )

    # Return JSON data for Chart.js
    return json.dumps({
        "community_labels": community_labels,
        "community_data": community_counts,
        "zone_labels": zone_labels,
        "zone_data": zone_counts,
        "largest_community": largest_community,
        "smallest_community": smallest_community,
        "largest_zone": largest_zone,
        "smallest_zone": smallest_zone,
        "analysis": analysis
    })
