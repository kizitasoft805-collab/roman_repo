import json
from settings.models import Year, Zone, Community, ApostolicMovement

def get_settings_distribution_analysis():
    """
    Fetches the count of total years, zones, communities,
    and apostolic movements for a bar chart visualization.
    """
    years_count = Year.objects.count()
    zones_count = Zone.objects.count()
    communities_count = Community.objects.count()
    movements_count = ApostolicMovement.objects.count()

    # Data and labels for the bar chart
    labels = ["Years", "Zones", "Communities", "Apostolic Movements"]
    data = [years_count, zones_count, communities_count, movements_count]

    # Construct a simple analysis message
    analysis = (
        f"There are **{years_count}** year(s), **{zones_count}** zone(s), "
        f"**{communities_count}** community(ies), and **{movements_count}** apostolic movement(s)."
    )

    # Return JSON data for Chart.js
    return json.dumps({
        "labels": labels,
        "data": data,
        "analysis": analysis,
        "years_count": years_count,
        "zones_count": zones_count,
        "communities_count": communities_count,
        "movements_count": movements_count,
    })
