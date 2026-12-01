# lee todo
# sessions and behavioural events


from datetime import timedelta


DEVICES = ["laptop", "tablet", "phone"]

SEARCH_TERMS = [
    "wireless headphones",
    "noise cancelling",
    "summer dress",
    "blue dress",
    "cotton shirt",
    "large sweater",
    "ceramic vase",
    "home decor",
    "decorative bowl",
    "linen trousers"
]


def generate_events(
    rng,
    count,
    now,
    users,
    products,
    variants
):
    user_ids = [u["user_id"] for u in users]

    product_ids = [
        p["product_id"] for p in products
    ]

    popular_products = rng.sample(
        product_ids,
        k=max(1, len(product_ids) // 10)
    )

    variants_by_product = {}

    for variant in variants:
        variants_by_product.setdefault(
            variant["product_id"], []
        ).append(variant)

    for i in range(count):

        user_id = rng.choice(user_ids)

        timestamp = now - timedelta(
            days=rng.randint(0, 364),
            seconds=rng.randint(0, 86399)
        )

        event_type = rng.choices(
            [
                "product_view",
                "search",
                "product_click",
                "cart_add"
            ],
            weights=[60, 20, 15, 5],
            k=1
        )[0]

        event = {
            "event_id": f"big-event-{10000 + i}",
            "user_id": user_id,
            "session_id": (
                f"big-session-{user_id}-"
                f"{timestamp:%Y%m%d%H}"
            ),
            "event_type": event_type,
            "timestamp": timestamp
        }

        if event_type == "search":

            event["search_term"] = rng.choice(
                SEARCH_TERMS
            )

            event["results_count"] = rng.randint(0, 100)

        else:

            product_id = rng.choice(
                popular_products
                if rng.random() < 0.4
                else product_ids
            )

            event["product_id"] = product_id

            if event_type == "product_view":

                event["duration_seconds"] = rng.randint(
                    5, 300
                )

            elif event_type == "product_click":

                event["source"] = rng.choice([
                    "search_results",
                    "recommendations",
                    "category_page"
                ])

            elif event_type == "cart_add":

                variant = rng.choice(
                    variants_by_product[product_id]
                )

                event["variant_id"] = variant["variant_id"]
                event["quantity"] = rng.randint(1, 3)

        yield event


def generate_sessions(rng, now, users):

    for user in users:

        user_id = user["user_id"]

        devices = rng.sample(
            DEVICES,
            k=rng.randint(1, 2)
        )

        for device in devices:

            yield {
                "session_id": (
                    f"live-big-{user_id}-{device}"
                ),
                "user_id": user_id,
                "device": device,
                "login_at": now - timedelta(
                    minutes=rng.randint(0, 25)
                )
            }
