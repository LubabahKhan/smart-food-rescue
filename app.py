import builtins
import csv
import os
from datetime import date
import matplotlib.pyplot as plt
filename = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "food_data.csv"
)
print("====================================")
print("         SMART FOOD RESCUE")
print("====================================")

if not os.path.exists(filename):
    with open(filename, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Date",
            "Product",
            "Prepared",
            "Sold",
            "Unsold",
            "Waste Percentage",
            "Unsold Production Cost"
          ])
        

number = int(input("How many products do you want to analyse? "))

total_prepared = 0
total_sold = 0
total_unsold = 0
total_cost = 0

for i in range(number):

    print("\nPRODUCT", i + 1)

    product = input("Enter product name: ").strip().title()
    prepared = int(input("Quantity prepared: "))
    sold = int(input("Quantity sold: "))
    cost = float(input("Cost per item: "))

    if prepared <= 0:
        print("Invalid prepared quantity!")
        continue

    if sold < 0 or sold > prepared:
        print("Invalid sold quantity!")
        continue

    if cost < 0:
        print("Invalid cost!")
        continue

       # Calculate results
    unsold = prepared - sold
    waste_percentage = (unsold / prepared) * 100
    unsold_cost = unsold * cost

    # Save information
    with open(filename, "a", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            date.today(),
            product,
            prepared,
            sold,
            unsold,
            waste_percentage,
            unsold_cost
        ])

    print("\nProduct:", product)
    print("Unsold quantity:", unsold)
    print("Waste percentage:", waste_percentage, "%")
    print("Production cost of unsold food: Rs.", unsold_cost)

    total_prepared += prepared
    total_sold += sold
    total_unsold += unsold
    total_cost += unsold_cost

print("\n====================================")
print("          OVERALL REPORT")
print("====================================")

print("Total prepared:", total_prepared)
print("Total sold:", total_sold)
print("Total unsold:", total_unsold)

if total_prepared > 0:
    overall_waste = (total_unsold / total_prepared) * 100
    print("Overall waste percentage:", overall_waste, "%")

print("Total production cost of unsold food: Rs.", total_cost)

print("====================================") 
# ==================================
# V2.1 - HISTORICAL DATA ANALYSIS
# ==================================

print("\n========== HISTORICAL ANALYSIS ==========")

product_data = {}

with open(filename, "r", newline="") as file:

    reader = csv.DictReader(file)

    for row in reader:

        product = row["Product"].strip().title()

        prepared = builtins.int(row["Prepared"])
        sold = int(row["Sold"])
        unsold = int(row["Unsold"])

        if product not in product_data:
            product_data[product] = {
                "prepared": 0,
                "sold": 0,
                "unsold": 0,
                "records": 0,
                "sales_history": []
            }

        product_data[product]["prepared"] += prepared
        product_data[product]["sold"] += sold
        product_data[product]["unsold"] += unsold
        product_data[product]["records"] += 1
        product_data[product]["sales_history"].append(sold)

for product, data in product_data.items():

    total_prepared = data["prepared"]
    total_unsold = data["unsold"]

    if total_prepared > 0:

        waste_percentage = (
            total_unsold / total_prepared
        ) * 100

        print("\nProduct:", product)
        print("Total prepared:", total_prepared)
        print("Total unsold:", total_unsold)
        print("Historical waste:", round(waste_percentage, 2), "%")

print("\n========================================")
# ==================================
# V2.2 - PRODUCT-WISE COMPARISON
# ==================================

print("\n========== PRODUCT-WISE COMPARISON ==========")

highest_product = None
highest_waste = -1

for product, data in product_data.items():

    total_prepared = data["prepared"]
    total_unsold = data["unsold"]

    if total_prepared > 0:
        waste_percentage = (total_unsold / total_prepared) * 100

        if waste_percentage > highest_waste:
            highest_waste = waste_percentage
            highest_product = product

if highest_product is not None:
    print("Product with highest historical waste:", highest_product)
    print("Waste percentage:", round(highest_waste, 2), "%")
else:
    print("No valid historical data available.")

print("=============================================")
# ==================================
# V2.3 - VISUAL REPORTS AND GRAPHS
# ==================================

print("\n========== VISUAL WASTE REPORT ==========")

product_names = []
waste_percentages = []

for product, data in product_data.items():

    total_prepared = data["prepared"]
    total_unsold = data["unsold"]

    if total_prepared > 0:
        waste_percentage = (total_unsold / total_prepared) * 100

        product_names.append(product)
        waste_percentages.append(waste_percentage)

if product_names:

    plt.figure(figsize=(10, 5))

    bars = plt.bar(product_names, waste_percentages)

    plt.title("Historical Food Waste by Product")
    plt.xlabel("Products")
    plt.ylabel("Waste Percentage (%)")

    plt.xticks(rotation=30)
    plt.ylim(0, 100)

    for bar, percentage in zip(bars, waste_percentages):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{percentage:.1f}%",
            ha="center",
            va="bottom"
        )

    plt.tight_layout()
    plt.show()

else:
    print("No data available for the graph.")

print("========================================")
# ==================================
# V3.0 - BASIC DECISION RULES
# ==================================

print("\n========== SMART RECOMMENDATIONS ==========")

threshold = 25
high_waste_found = False

for product, data in product_data.items():

    total_prepared = data["prepared"]
    total_unsold = data["unsold"]

    if total_prepared > 0:

        waste_percentage = (total_unsold / total_prepared) * 100

        if waste_percentage >= threshold:

            high_waste_found = True

            print("\nWARNING:", product)
            print("Historical waste:",
                  round(waste_percentage, 2), "%")
            print("Recommendation: Review production levels.")

if not high_waste_found:
    print("No products crossed the high-waste threshold.")

print("============================================")
# ==================================
# V3.1 - PRODUCTION RECOMMENDATIONS
# ==================================

print("\n========== PRODUCTION RECOMMENDATIONS ==========")

for product, data in product_data.items():

    total_sold = data["sold"]
    records = data["records"]

    if records > 0:

        average_sales = total_sold / records
        suggested_production = round(average_sales)

        print("\nProduct:", product)
        print("Average sales:", round(average_sales, 2))
        print("Suggested next production:",
              suggested_production)

print("================================================")

# V3.2 - DEMAND ESTIMATION

print("\n========== DEMAND ESTIMATION ==========")

for product, data in product_data.items():
    sales_history = data["sales_history"]

    if len(sales_history) >= 3:
        recent_sales = sales_history[-3:]
        estimated_demand = sum(recent_sales) / len(recent_sales)

        print("\nProduct:", product)
        print("Latest 3 sales:", recent_sales)
        print("Estimated demand:", round(estimated_demand, 2))

    elif len(sales_history) > 0:
        estimated_demand = sum(sales_history) / len(sales_history)

        print("\nProduct:", product)
        print("Not enough records for a 3-record moving average.")
        print("Average of available records:", round(estimated_demand, 2))

    else:
        print("\nProduct:", product)
        print("No sales history available.")
# V3.3 - SURPLUS MANAGEMENT

print("\n========== SURPLUS MANAGEMENT ==========")

for product, data in product_data.items():
    total_unsold = data["unsold"]

    print("\nProduct:", product)
    print("Total historical unsold units:", total_unsold)

    if total_unsold > 0:
        print("Suggestion: Review why this product remains unsold.")
        print("Check the current batch's food safety before taking action.")
        print("If confirmed safe, consider permitted discounts or donation.")
        print("If safety cannot be confirmed, do not sell or donate it.")
    else:
        print("No historical unsold units recorded.")
