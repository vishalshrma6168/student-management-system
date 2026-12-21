sales = [
    {"product": "Laptop", "quantity": 2, "price": 800},
    {"product": "Mouse", "quantity": 10, "price": 20},
    {"product": "Keyboard", "quantity": 5, "price": 40},
    {"product": "Laptop", "quantity": 3, "price": 800}
]

total_revenue = 0
product_sales = {}

for item in sales:
    revenue = item["quantity"] * item["price"]
    total_revenue += revenue

    product = item["product"]
    product_sales[product] = product_sales.get(product, 0) + item["quantity"]

print("Total Revenue:", total_revenue)
print("Product Sales:", product_sales)
print("Best Selling Product:", max(product_sales, key=product_sales.get))