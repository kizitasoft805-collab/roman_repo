from django.utils.timezone import now
from django.db.models import Sum
from finance.models import Offerings, Tithe, DonationItemFund, FacilityRenting
import json

def get_offerings_data():
    """
    Fetches total offerings per date for the current year and returns JSON data
    for visualization with JavaScript.
    """
    current_year = now().year

    # Query the total amount collected per date in the current year
    offerings_data = Offerings.objects.filter(date_given__year=current_year).values(
        'date_given'
    ).annotate(total_amount=Sum('amount')).order_by('date_given')

    if not offerings_data:
        return json.dumps({
            "labels": [],
            "data": [],
            "highest_date": None,
            "lowest_date": None,
            "analysis": "No offerings data available for the current year."
        })

    # Extract labels (Dates) and values (Total Offerings)
    labels = [item['date_given'].strftime('%Y-%m-%d') for item in offerings_data]
    data = [float(item['total_amount']) for item in offerings_data]

    # Identify highest and lowest offerings
    if data:
        highest_amount = max(data)
        lowest_amount = min(data)
        highest_index = data.index(highest_amount)
        lowest_index = data.index(lowest_amount)
        highest_date = labels[highest_index]
        lowest_date = labels[lowest_index]
    else:
        highest_date = None
        lowest_date = None
        highest_amount = 0
        lowest_amount = 0

    # Generate analysis
    analysis = (
        f"The highest offering was on **{highest_date}**, with a total amount of **TZS {highest_amount:,.2f}**. "
        f"The lowest offering was on **{lowest_date}**, with **TZS {lowest_amount:,.2f}**. "
        f"This analysis helps track offering trends and financial growth in the church."
    )

    return json.dumps({
        "labels": labels,
        "data": data,
        "highest_date": highest_date,
        "lowest_date": lowest_date,
        "analysis": analysis
    })

def get_tithes_data():
    """
    Fetches total tithes per date for the current year and returns JSON data
    for visualization with JavaScript.
    """
    current_year = now().year

    # Query the total amount collected per date in the current year
    tithes_data = Tithe.objects.filter(date_given__year=current_year).values(
        'date_given'
    ).annotate(total_amount=Sum('amount')).order_by('date_given')

    if not tithes_data:
        return json.dumps({
            "labels": [],
            "data": [],
            "highest_date": None,
            "lowest_date": None,
            "analysis": "No tithes data available for the current year."
        })

    # Extract labels (Dates) and values (Total Tithes)
    labels = [item['date_given'].strftime('%Y-%m-%d') for item in tithes_data]
    data = [float(item['total_amount']) for item in tithes_data]

    # Identify highest and lowest tithes
    if data:
        highest_amount = max(data)
        lowest_amount = min(data)
        highest_index = data.index(highest_amount)
        lowest_index = data.index(lowest_amount)
        highest_date = labels[highest_index]
        lowest_date = labels[lowest_index]
    else:
        highest_date = None
        lowest_date = None
        highest_amount = 0
        lowest_amount = 0

    # Generate analysis
    analysis = (
        f"The highest tithe was on **{highest_date}**, with a total amount of **TZS {highest_amount:,.2f}**. "
        f"The lowest tithe was on **{lowest_date}**, with **TZS {lowest_amount:,.2f}**. "
        f"This analysis helps track tithing trends and financial growth in the church."
    )

    return json.dumps({
        "labels": labels,
        "data": data,
        "highest_date": highest_date,
        "lowest_date": lowest_date,
        "analysis": analysis
    })

def get_special_contributions_data():
    """
    Fetches total funds per Special Contribution for the current year and
    returns JSON data for visualization with Chart.js.
    """
    # Query all DonationItemFund for the current year
    item_funds = DonationItemFund.objects.filter(year__is_current=True)

    if not item_funds.exists():
        return json.dumps({
            "labels": [],
            "data": [],
            "highest_contribution": None,
            "lowest_contribution": None,
            "analysis": "No Special Contributions data available for the current year."
        })

    # Group and sum by SpecialContribution name
    grouped_data = (
        item_funds
        .values('contribution_type__name')
        .annotate(total_amount=Sum('amount'))
        .order_by('-total_amount')
    )

    # Extract labels (contribution names) and values (total amounts)
    labels = [item['contribution_type__name'] for item in grouped_data]
    data = [float(item['total_amount']) for item in grouped_data]

    # Identify highest and lowest contributions
    if data:
        highest_amount = max(data)
        lowest_amount = min(data)
        highest_index = data.index(highest_amount)
        lowest_index = data.index(lowest_amount)
        highest_contribution = labels[highest_index]
        lowest_contribution = labels[lowest_index]
    else:
        highest_contribution = None
        lowest_contribution = None
        highest_amount = 0
        lowest_amount = 0

    # Generate an analysis message
    analysis = (
        f"The highest special contribution is **{highest_contribution}** at "
        f"**TZS {highest_amount:,.2f}**, while the lowest is **{lowest_contribution}** with "
        f"**TZS {lowest_amount:,.2f}**. This helps the church understand the distribution of special contributions."
    )

    return json.dumps({
        "labels": labels,
        "data": data,
        "highest_contribution": highest_contribution,
        "lowest_contribution": lowest_contribution,
        "analysis": analysis
    })

def get_asset_finance_data():
    """
    Retrieves total financial data for each church asset in the current year.
    Returns JSON data for frontend visualization.
    """
    # Fetch total rental income per asset in the current year
    assets_data = FacilityRenting.objects.filter(year__is_current=True).values(
        'property_rented__name'
    ).annotate(total_income=Sum('amount'))

    # If no data exists, return an empty dataset
    if not assets_data:
        return json.dumps({
            "labels": [],
            "data": [],
            "highest_asset": None,
            "lowest_asset": None,
            "analysis": "No asset financial data available for the current year."
        })

    # Extract labels (Asset Names) and values (Total Income)
    labels = [item['property_rented__name'] for item in assets_data]
    data = [float(item['total_income']) for item in assets_data]

    # Determine highest and lowest asset values
    if data:
        highest_income = max(data)
        lowest_income = min(data)
        highest_index = data.index(highest_income)
        lowest_index = data.index(lowest_income)
        highest_asset = labels[highest_index]
        lowest_asset = labels[lowest_index]
    else:
        highest_asset = None
        lowest_asset = None
        highest_income = 0
        lowest_income = 0

    # Generate Analysis
    analysis = (
        f"The asset with the highest financial contribution is **{highest_asset}** with **TZS {highest_income:,.2f}**. "
        f"The asset with the lowest financial contribution is **{lowest_asset}** with **TZS {lowest_income:,.2f}**. "
        f"This analysis helps in decision-making regarding property utilization and rental strategy."
    )

    return json.dumps({
        "labels": labels,
        "data": data,
        "highest_asset": highest_asset,
        "lowest_asset": lowest_asset,
        "analysis": analysis
    })