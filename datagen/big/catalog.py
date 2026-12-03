
# Generates synthetic products, variants, inventory, and category-specific attributes for Part 3.


from decimal import Decimal
from itertools import product

def generate_catalog(rng, count, categories):
    products = []
    variants = []
    documents = []

    variant_id = 10000

    for product_id in range(10000, 10000 + count):

        # Weighted product distribution:
        # 20% headphones, 50% fashion, 30% home decor.
        category_id = rng.choices(
            [1, 2, 3],
            weights=[20, 50, 30],
            k=1
        )[0]

        category = categories[category_id]

        # Define category-specific attributes and available sizes and colors.
        if category_id == 1:
            name = rng.choice([
                "Wireless Headphones",
                "Studio Headphones",
                "Noise-Cancelling Headphones",
                "Bluetooth Headphones"
            ])

            price = Decimal(rng.randint(3000, 40000)) / Decimal(100)

            attributes = {
                "battery_life_hours": rng.randint(10, 60),
                "connectivity": ["Bluetooth", "USB-C"],
                "noise_cancelling": rng.choice([True, False]),
                "ports": ["USB-C"],
                "weight_g": rng.randint(150, 400)
            }

            sizes = [None]
            colors = ["Black", "White", "Blue"]

        elif category_id == 2:
            name = rng.choice([
                "Summer Dress",
                "Cotton Shirt",
                "Linen Trousers",
                "Knit Sweater",
                "Casual Jacket"
            ])

            price = Decimal(rng.randint(1500, 20000)) / Decimal(100)

            attributes = {
                "material": rng.choice([
                    "Cotton", "Linen", "Wool", "Polyester"
                ]),
                "fit": rng.choice(["Regular", "Slim", "Relaxed"]),
                "length": rng.choice(["Short", "Midi", "Long"]),
                "care_instructions": "Machine wash cold"
            }

            sizes = ["S", "M", "L", "XL"]
            colors = rng.sample(
                ["Blue", "Black", "White", "Red", "Brown"],
                k=2
            )

        else:
            name = rng.choice([
                "Ceramic Vase",
                "Decorative Bowl",
                "Stoneware Planter"
            ])

            price = Decimal(rng.randint(1000, 15000)) / Decimal(100)

            attributes = {
                "ceramic_type": rng.choice([
                    "Porcelain", "Stoneware", "Earthenware"
                ]),
                "finish": rng.choice(["Matte", "Glossy"]),
                "dimensions": {
                    "height_cm": rng.randint(10, 50),
                    "diameter_cm": rng.randint(5, 30)
                },
                "weight_g": rng.randint(200, 2500),
                "care_instructions": "Hand wash"
            }

            sizes = [None]
            colors = ["White", "Terracotta"]

        name = f"{name} {product_id}"

        # MySQL stores core product information and pricing.    
        products.append({
            "product_id": product_id,
            "category_id": category_id,
            "name": name,
            "base_price": price,
            "restocking_fee_pct": Decimal(
                rng.choice([0, 5, 10, 15])
            )
        })

        # MongoDB stores descriptive attributes.
        # product_id matches the corresponding MySQL record.
        documents.append({
            "product_id": product_id,
            "name": name,
            "category": category,
            "attributes": attributes
        })

        # Generate every size and color combination.
        # Each variant has its own SKU and stock quantity.
        for size, color in product(sizes, colors):

            # Generate varied inventory levels, including
            # low-stock and out-of-stock variants.
            stock = rng.choices(
                [
                    rng.randint(0, 4),
                    rng.randint(5, 20),
                    rng.randint(21, 100)
                ],
                weights=[15, 35, 50],
                k=1
            )[0]

            variants.append({
                "variant_id": variant_id,
                "product_id": product_id,
                "sku": f"SKU-{variant_id}",
                "size": size,
                "color": color,
                "stock_quantity": stock
            })

            variant_id += 1

    return products, variants, documents
