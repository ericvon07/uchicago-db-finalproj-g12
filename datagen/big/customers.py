
# Generates synthetic users and their associated addresses
# for the full-scale Part 3 dataset.


from datetime import timedelta


FIRST_NAMES = [
    "Emma", "James", "Olivia", "Noah",
    "Ava", "Liam", "Mia", "Lucas",
    "Sophia", "Ethan", "Isabella", "Daniel"
]

LAST_NAMES = [
    "Smith", "Johnson", "Lee", "Brown",
    "Wilson", "Kim", "Davis", "Miller",
    "Garcia", "Taylor", "Anderson"
]

LOCATIONS = [
    ("Chicago", "IL", "60601"),
    ("New York", "NY", "10001"),
    ("Los Angeles", "CA", "90001"),
    ("Boston", "MA", "02108"),
    ("Seattle", "WA", "98101")
]


def generate_customers(rng, count, now):
    users = []
    addresses = []

    for user_id in range(10000, 10000 + count):

        first_name = rng.choice(FIRST_NAMES)
        last_name = rng.choice(LAST_NAMES)

        city, state, postal_code = rng.choice(LOCATIONS)

    # Accounts are created before the 12-month activity
    # window to ensure purchases and behavior events
    # never occur before the user's account exists.

        created_at = now - timedelta(
            days=rng.randint(365, 730)
        )

        users.append({
            "user_id": user_id,
            "name": f"{first_name} {last_name}",
            "email": f"user{user_id}@example.test",
            # Placeholder for synthetic accounts only.
            # These are not functional authentication credentials.
            "password_hash": "synthetic-placeholder",
            "created_at": created_at
        })

        addresses.append({
            "address_id": user_id,
            "user_id": user_id,
            "line1": f"{rng.randint(1, 9999)} Example Street",
            "city": city,
            "state": state,
            "postal_code": postal_code,
            "country": "US"
        })

    return users, addresses
