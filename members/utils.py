import json
from django.db.models import Count
from members.models import ChurchMember
from settings.models import Community, Zone, ApostolicMovement

def get_membership_distribution_analysis():
    """
    Fetches the count of members per community, zone, and apostolic movement.
    Returns JSON data for visualization.
    """

    # Get total members
    total_members = ChurchMember.objects.count()
    total_active_members = ChurchMember.objects.filter(status="Active").count()
    total_inactive_members = ChurchMember.objects.filter(status="Inactive").count()

    # Get members count by community
    members_by_community = (
        ChurchMember.objects.values("community__name")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    # Get members count by zone
    members_by_zone = (
        ChurchMember.objects.values("community__zone__name")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    # Get members count by apostolic movement
    members_by_movement = (
        ChurchMember.objects.values("apostolic_movement__name")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    # Filter out communities and zones with no members
    community_labels = [entry["community__name"] for entry in members_by_community if entry["community__name"]]
    community_counts = [entry["count"] for entry in members_by_community if entry["community__name"]]

    zone_labels = [entry["community__zone__name"] for entry in members_by_zone if entry["community__zone__name"]]
    zone_counts = [entry["count"] for entry in members_by_zone if entry["community__zone__name"]]

    movement_labels = [entry["apostolic_movement__name"] for entry in members_by_movement if entry["apostolic_movement__name"]]
    movement_counts = [entry["count"] for entry in members_by_movement if entry["apostolic_movement__name"]]

    # Calculate percentages for communities and zones
    community_percentages = [
        round((count / total_members) * 100, 2) if total_members > 0 else 0
        for count in community_counts
    ]

    zone_percentages = [
        round((count / total_members) * 100, 2) if total_members > 0 else 0
        for count in zone_counts
    ]

    # Generate an analysis message
    analysis = (
        f"The church has a total of **{total_members}** members, with **{total_active_members}** active and **{total_inactive_members}** inactive. "
        f"Members are distributed across various **communities and zones**, with the highest concentration in some communities. "
        f"The church also has members engaged in various **apostolic movements**, contributing to different spiritual and social initiatives."
    )

    # Return JSON data for Chart.js
    return json.dumps({
        "community_labels": community_labels,
        "community_data": community_percentages,
        "zone_labels": zone_labels,
        "zone_data": zone_percentages,
        "movement_labels": movement_labels,
        "movement_data": movement_counts,
        "total_members": total_members,
        "total_active_members": total_active_members,
        "total_inactive_members": total_inactive_members,
        "analysis": analysis
    })
