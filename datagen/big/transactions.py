# lee todo
# carts, orders, payments, shipments, returns


import random
from datetime import timedelta
from decimal import Decimal
from itertools import count

from datagen.common.fixture import money, TAX_RATE


DEVICES = ["laptop", "tablet", "phone"]

TRANSACTION_TABLES = (
    "carts",
    "cart_items",
    "orders",
    "order_items",
    "payments",
    "shipments",
    "returns"
)


def generate_transactions(
    seed,
    now,
    users,
    variants,
    products,
    shipping_options,
    order_count
):
    rng = random.Random(seed)

    ids = {
        table: count(10000)
        for table in TRANSACTION_TABLES
    }

    user_ids = [u["user_id"] for u in users]

    product_map = {
        p["product_id"]: p
        for p in products
    }

    # Repeated customer activity and popular products.
    popular = rng.sample(
        variants,
        k=max(1, len(variants) // 10)
    )

    def basket():
        pool = popular if rng.random() < 0.4 else variants

        return [
            (variant, rng.randint(1, 3))
            for variant in rng.sample(
                pool,
                k=rng.randint(1, min(4, len(pool)))
            )
        ]

    # Completed or attempted orders.
    for _ in range(order_count):

        user_id = rng.choice(user_ids)
        cart_id = next(ids["carts"])
        order_id = next(ids["orders"])

        ordered_at = now - timedelta(
            days=rng.randint(0, 363),
            seconds=rng.randint(0, 86399)
        )

        created_at = ordered_at - timedelta(
            hours=rng.randint(1, 24)
        )

        shipping = rng.choice(shipping_options)

        age = (now - ordered_at).days

        if rng.random() < 0.03:
            status = "cancelled"
        elif age >= shipping["estimated_days"] + 1:
            status = "delivered"
        elif age >= 1:
            status = "shipped"
        else:
            status = "placed"

        items = basket()

        yield "carts", {
            "cart_id": cart_id,
            "user_id": user_id,
            "status": "converted",
            "last_device": rng.choice(DEVICES),
            "created_at": created_at,
            "updated_at": ordered_at
        }

        subtotal = Decimal("0")
        purchased_items = []

        for variant, quantity in items:

            variant_id = variant["variant_id"]
            product = product_map[variant["product_id"]]
            unit_price = product["base_price"]

            subtotal += unit_price * quantity

            yield "cart_items", {
                "cart_item_id": next(ids["cart_items"]),
                "cart_id": cart_id,
                "variant_id": variant_id,
                "quantity": quantity
            }

            item = {
                "order_item_id": next(ids["order_items"]),
                "order_id": order_id,
                "variant_id": variant_id,
                "quantity": quantity,
                "unit_price": unit_price
            }

            purchased_items.append(item)
            yield "order_items", item

        tax = money(subtotal * TAX_RATE)
        fee = shipping["fee"]
        total = money(subtotal + tax + fee)

        yield "orders", {
            "order_id": order_id,
            "user_id": user_id,
            "cart_id": cart_id,
            "order_date": ordered_at,
            "status": status,
            "tax_amount": tax,
            "shipping_fee": fee,
            "total_amount": total
        }

        yield "payments", {
            "payment_id": next(ids["payments"]),
            "order_id": order_id,
            "payment_method": rng.choice([
                "credit_card", "bank_account"
            ]),
            "provider_token": f"tok_big_{order_id}",
            "amount": total,
            "status": (
                "declined"
                if status == "cancelled"
                else "approved"
            ),
            "created_at": ordered_at
        }

        ship_date = (
            ordered_at + timedelta(days=1)
        ).date()

        delivery_date = ship_date + timedelta(
            days=shipping["estimated_days"]
        )

        if status != "cancelled":

            shipment_status = {
                "placed": "pending",
                "shipped": "in_transit",
                "delivered": "delivered"
            }[status]

            yield "shipments", {
                "shipment_id": next(ids["shipments"]),
                "order_id": order_id,
                "shipping_option_id": shipping[
                    "shipping_option_id"
                ],
                "address_id": user_id,
                "tracking_number": (
                    None if shipment_status == "pending"
                    else f"TRACK-{order_id}"
                ),
                "status": shipment_status,
                "expected_ship_date": ship_date,
                "expected_delivery_date": delivery_date
            }

        # Some delivered orders produce returns.
        if (
            status == "delivered"
            and age >= shipping["estimated_days"] + 10
            and rng.random() < 0.07
        ):
            item = rng.choice(purchased_items)

            variant = next(
                v for v, q in items
                if v["variant_id"] == item["variant_id"]
            )

            product = product_map[variant["product_id"]]

            quantity = rng.randint(1, item["quantity"])

            amount = item["unit_price"] * quantity

            restocking_fee = money(
                amount * product["restocking_fee_pct"] / 100
            )

            refund = money(amount - restocking_fee)

            yield "returns", {
                "return_id": next(ids["returns"]),
                "order_item_id": item["order_item_id"],
                "quantity": quantity,
                "return_type": "refund",
                "status": rng.choice([
                    "requested", "received", "completed"
                ]),
                "refund_amount": refund,
                "restocking_fee": restocking_fee,
                "exchange_variant_id": None,
                "requested_at": ordered_at + timedelta(
                    days=shipping["estimated_days"] + 5
                )
            }

    # Active and abandoned carts.
    # Each new user can have at most one active cart.

    active_users = set(
        rng.sample(
            user_ids,
            k=max(1, len(user_ids) // 3)
        )
    )

    for user_id in user_ids:

        for status in (
            ["abandoned", "active"]
            if user_id in active_users
            else ["abandoned"]
        ):
            cart_id = next(ids["carts"])

            created_at = now - timedelta(
                days=rng.randint(
                    1, 28 if status == "active" else 364
                )
            )

            yield "carts", {
                "cart_id": cart_id,
                "user_id": user_id,
                "status": status,
                "last_device": rng.choice(DEVICES),
                "created_at": created_at,
                "updated_at": created_at + timedelta(hours=1)
            }

            for variant, quantity in basket():

                yield "cart_items", {
                    "cart_item_id": next(ids["cart_items"]),
                    "cart_id": cart_id,
                    "variant_id": variant["variant_id"],
                    "quantity": quantity
                }
