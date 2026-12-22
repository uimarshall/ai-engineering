#!/usr/bin/env python3
# Use Python 3 when running this file directly on Unix-like systems.
"""Estimate a few monthly cloud costs using rates supplied by the user."""  # Describe the script's purpose.

import argparse  # Read usage and price assumptions from command-line arguments.


def non_negative_float(value):  # Define a parser that accepts numeric values of zero or more.
    """Convert an argument to a non-negative float or report a clear input error."""  # Document this helper.
    number = float(value)  # Convert the text provided on the command line into a number.
    if number < 0:  # Reject negative usage values and rates.
        raise argparse.ArgumentTypeError("value must be zero or greater")  # Show a helpful command-line error.
    return number  # Give argparse the validated numeric value.


def main():  # Define the program entry point.
    parser = argparse.ArgumentParser(description="Estimate selected monthly cloud costs.")  # Create the command-line parser.
    parser.add_argument("--compute-hours", required=True, type=non_negative_float, help="Billable compute hours in the month.")  # Accept estimated compute hours.
    parser.add_argument("--compute-hourly-rate", required=True, type=non_negative_float, help="Price per compute hour in your chosen currency.")  # Accept the compute unit price.
    parser.add_argument("--storage-gb-month", required=True, type=non_negative_float, help="Average billable storage in GB-months.")  # Accept estimated stored capacity.
    parser.add_argument("--storage-rate-per-gb-month", required=True, type=non_negative_float, help="Price per GB-month in your chosen currency.")  # Accept the storage unit price.
    parser.add_argument("--requests-million", required=True, type=non_negative_float, help="Billable requests, expressed in millions.")  # Accept request volume in millions.
    parser.add_argument("--price-per-million-requests", required=True, type=non_negative_float, help="Price per million requests in your chosen currency.")  # Accept the request unit price.
    parser.add_argument("--egress-gb", required=True, type=non_negative_float, help="Estimated outbound internet transfer in GB.")  # Accept estimated outbound data volume.
    parser.add_argument("--egress-rate-per-gb", required=True, type=non_negative_float, help="Price per outbound GB in your chosen currency.")  # Accept the outbound transfer unit price.
    parser.add_argument("--currency", default="USD", help="Currency label used for every rate (default: USD).")  # Let the user label the rates consistently.
    args = parser.parse_args()  # Validate the supplied command-line arguments and store them.

    compute_cost = args.compute_hours * args.compute_hourly_rate  # Estimate compute charges from hours and hourly rate.
    storage_cost = args.storage_gb_month * args.storage_rate_per_gb_month  # Estimate storage charges from capacity and monthly rate.
    request_cost = args.requests_million * args.price_per_million_requests  # Estimate request charges from millions of requests and unit rate.
    egress_cost = args.egress_gb * args.egress_rate_per_gb  # Estimate outbound data charges from GB and rate per GB.
    line_items = {  # Group the calculated categories so they can be printed consistently.
        "Compute": compute_cost,  # Add the estimated compute amount to the output.
        "Storage": storage_cost,  # Add the estimated storage amount to the output.
        "Requests": request_cost,  # Add the estimated request amount to the output.
        "Outbound data": egress_cost,  # Add the estimated outbound data amount to the output.
    }  # Finish creating the category-to-cost mapping.
    total = sum(line_items.values())  # Add the selected categories to get a partial estimate.

    print("Illustrative monthly estimate (not a provider quote):")  # Label the output to avoid confusing it with an invoice.
    for label, amount in line_items.items():  # Visit each category and its calculated amount.
        print(f"  {label:14} {args.currency} {amount:,.2f}")  # Print one formatted estimate line.
    print(f"  {'Subtotal':14} {args.currency} {total:,.2f}")  # Print the subtotal for the included categories.
    print("Excluded: taxes, discounts, free-tier rules, backups, IPs, gateways, logs, and other services.")  # Name important omissions.
    print("Check current regional prices and billing details in your provider console.")  # Remind the user to verify their assumptions.


if __name__ == "__main__":  # Run the entry point only when this file is executed directly.
    main()  # Start the command-line program.
