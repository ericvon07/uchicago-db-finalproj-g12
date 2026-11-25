"""
The hand-written fixture: a small, complete world written on purpose.

It holds the catalog (3 categories, 12 products, 28 variants), 6 users including Sarah,
and their full history: carts, orders, payments, shipments, returns, sessions, views,
and searches. Every row is here for a reason, so Part 2 query results can be checked
by hand, and the data includes edge cases that wrong queries get wrong.

- datagen/small writes the fixture alone.
- datagen/big writes the fixture plus random data. All fixture ids are below 10,000,
  so the big generator starts its ids at 10,000. The big generator must not create
  another user named Sarah.

Timestamps are relative ("N days ago at HH:MM", UTC) and resolved by build(now), so
"the past 30 days" and "the past six months" always contain data.
"""

# Data Generator to start writing and testing the problem 2 queries.
# Fixture/Catalog code was 100% written by AI.

# Data contracts were decided by our group during planning.
# Data sampling from SMALL version matches what is required in Part 2 problem statement.

import random
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from datagen.common.writer import CsvValue

Row = dict[str, CsvValue]
Document = dict[str, Any]

CENT = Decimal("0.01")
TAX_RATE = Decimal("0.08")
PASSWORD_HASH = "$2b$12$" + "x" * 53  # placeholder bcrypt-shaped hash

# --------------------------------------------------------------------------- catalog

CATEGORIES: dict[int, str] = {1: "Headphones", 2: "Fashion", 3: "Home Decor"}


@dataclass(frozen=True)
class Product:
    product_id: int
    category_id: int
    name: str
    base_price: Decimal
    restocking_fee_pct: Decimal
    attributes: (
        Document  # descriptive attributes (MongoDB); shape depends on the category
    )


PRODUCTS: list[Product] = [
    Product(
        501,
        1,
        "Wireless Headphones",
        Decimal("149.99"),
        Decimal("0"),
        {
            "battery_life_hours": 30,
            "connectivity": ["Bluetooth 5.3"],
            "noise_cancelling": False,
            "ports": ["USB-C"],
            "weight_g": 250,
        },
    ),
    Product(
        502,
        2,
        "Blue Summer Dress",
        Decimal("79.90"),
        Decimal("10"),
        {
            "material": "Cotton",
            "fit": "Regular",
            "length": "Midi",
            "care_instructions": "Machine wash cold",
        },
    ),
    Product(
        503,
        3,
        "Ceramic Vase",
        Decimal("45.00"),
        Decimal("15"),
        {
            "ceramic_type": "Stoneware",
            "finish": "Matte",
            "dimensions": {"height_cm": 28, "diameter_cm": 14},
        },
    ),
    Product(
        504,
        1,
        "Noise-Cancelling Headphones",
        Decimal("299.00"),
        Decimal("0"),
        {
            "battery_life_hours": 40,
            "connectivity": ["Bluetooth 5.3", "3.5mm jack"],
            "noise_cancelling": True,
            "ports": ["USB-C", "3.5mm"],
            "weight_g": 290,
        },
    ),
    Product(
        505,
        1,
        "Sport Earbuds",
        Decimal("89.00"),
        Decimal("0"),
        {
            "battery_life_hours": 8,
            "connectivity": ["Bluetooth 5.2"],
            "noise_cancelling": False,
            "water_resistance": "IPX5",
            "weight_g": 12,
        },
    ),
    Product(
        506,
        2,
        "Linen Shirt",
        Decimal("59.90"),
        Decimal("10"),
        {
            "material": "Linen",
            "fit": "Relaxed",
            "sleeve": "Long",
            "care_instructions": "Hand wash",
        },
    ),
    Product(
        507,
        2,
        "Denim Jacket",
        Decimal("120.00"),
        Decimal("10"),
        {
            "material": "Denim",
            "fit": "Slim",
            "closure": "Buttons",
            "care_instructions": "Machine wash cold, inside out",
        },
    ),
    Product(
        508,
        2,
        "Silk Scarf",
        Decimal("35.00"),
        Decimal("5"),
        {
            "material": "Silk",
            "dimensions": {"length_cm": 180, "width_cm": 70},
            "care_instructions": "Dry clean only",
        },
    ),
    Product(
        509,
        3,
        "Table Lamp",
        Decimal("65.00"),
        Decimal("15"),
        {
            "material": "Brass",
            "bulb_type": "E26 LED",
            "dimensions": {"height_cm": 45, "diameter_cm": 25},
        },
    ),
    Product(
        510,
        2,
        "Leather Belt",
        Decimal("40.00"),
        Decimal("10"),
        {"material": "Leather", "buckle": "Silver", "care_instructions": "Wipe clean"},
    ),
    Product(
        511,
        3,
        "Scented Candle",
        Decimal("18.00"),
        Decimal("15"),
        {"scent": "Vanilla", "burn_time_hours": 40, "material": "Soy wax"},
    ),
    Product(
        512,
        2,
        "Floral Wrap Dress",
        Decimal("95.00"),
        Decimal("10"),
        {
            "material": "Viscose",
            "fit": "Wrap",
            "length": "Knee",
            "care_instructions": "Machine wash gentle",
        },
    ),
]
PRODUCT_BY_ID: dict[int, Product] = {p.product_id: p for p in PRODUCTS}


@dataclass(frozen=True)
class Variant:
    variant_id: int
    product_id: int
    size: str | None
    color: str | None
    stock_quantity: int


VARIANTS: list[Variant] = [
    Variant(1, 501, None, "Black", 12),
    Variant(2, 501, None, "White", 3),
    Variant(3, 502, "S", "Blue", 2),
    Variant(4, 502, "M", "Blue", 7),
    Variant(5, 502, "L", "Blue", 4),
    Variant(6, 503, None, "White", 9),
    Variant(7, 503, None, "Terracotta", 5),
    Variant(8, 504, None, "Black", 6),
    Variant(9, 505, None, "Black", 15),
    Variant(10, 505, None, "Blue", 0),
    Variant(11, 506, "S", "White", 8),
    Variant(12, 506, "M", "White", 1),
    Variant(13, 506, "L", "White", 6),
    Variant(14, 506, "M", "Blue", 10),
    Variant(15, 506, "L", "Blue", 3),
    Variant(16, 507, "M", "Blue", 5),
    Variant(17, 507, "L", "Blue", 2),
    Variant(18, 507, "L", "Black", 0),
    Variant(19, 508, None, "Blue", 0),
    Variant(20, 508, None, "Red", 11),
    Variant(21, 509, None, "Brass", 4),
    Variant(22, 510, "M", "Brown", 7),
    Variant(23, 510, "L", "Brown", 9),
    Variant(24, 511, None, "Ivory", 20),
    Variant(25, 512, "S", "Red", 6),
    Variant(26, 512, "M", "Red", 0),
    Variant(27, 512, "L", "Red", 1),
    Variant(28, 512, "M", "Green", 8),
]
VARIANT_BY_ID: dict[int, Variant] = {v.variant_id: v for v in VARIANTS}

# shipping_option_id: (name, fee, estimated_days)
SHIPPING_OPTIONS: dict[int, tuple[str, Decimal, int]] = {
    1: ("Standard", Decimal("5.99"), 5),
    2: ("Express", Decimal("14.99"), 2),
    3: ("Next Day", Decimal("24.99"), 1),
}

# --------------------------------------------------------------------------- people

# user_id: (name, email, created N days ago)
USERS: dict[int, tuple[str, str, int]] = {
    101: ("Sarah", "sarah@example.com", 400),
    102: ("Alex", "alex@example.com", 380),
    103: ("Priya", "priya@example.com", 220),
    104: ("Marcus", "marcus@example.com", 350),
    105: ("Lena", "lena@example.com", 120),
    106: ("Tom", "tom@example.com", 60),  # never ordered
}

# address_id: (user_id, line1, city, state, postal_code, country)
ADDRESSES: dict[int, tuple[int, str, str, str, str, str]] = {
    1: (101, "5500 S Shore Dr, Apt 4B", "Chicago", "IL", "60637", "US"),
    2: (101, "1100 E 57th St", "Chicago", "IL", "60637", "US"),
    3: (102, "233 S Wacker Dr", "Chicago", "IL", "60606", "US"),
    4: (103, "350 5th Ave", "New York", "NY", "10118", "US"),
    5: (104, "600 Congress Ave", "Austin", "TX", "78701", "US"),
    6: (105, "1 Market St", "San Francisco", "CA", "94105", "US"),
    7: (106, "100 Federal St", "Boston", "MA", "02110", "US"),
}

# --------------------------------------------------------------------------- orders


@dataclass(frozen=True)
class Order:
    order_id: int
    user_id: int
    days_ago: int
    at: str  # "HH:MM", UTC
    status: str
    device: str  # last device of the cart that became this order
    items: tuple[tuple[int, int], ...]  # (variant_id, quantity)
    shipping_option_id: int
    address_id: int
    shipment_status: str
    payments: tuple[tuple[str, str], ...]  # (payment_method, status), in attempt order


ORDERS: list[Order] = [
    # Sarah
    Order(
        1001,
        101,
        200,
        "14:30",
        "delivered",
        "laptop",
        ((1, 1), (20, 1)),
        1,
        1,
        "delivered",
        (("credit_card", "approved"),),
    ),
    Order(
        1002,
        101,
        140,
        "10:05",
        "delivered",
        "tablet",
        ((4, 1), (6, 1)),
        2,
        1,
        "delivered",
        (("credit_card", "declined"), ("bank_account", "approved")),
    ),
    Order(
        1003,
        101,
        75,
        "20:15",
        "delivered",
        "laptop",
        ((12, 2), (22, 1)),
        1,
        1,
        "delivered",
        (("credit_card", "approved"),),
    ),
    Order(
        1004,
        101,
        40,
        "09:40",
        "delivered",
        "phone",
        ((9, 1), (16, 1), (22, 1)),
        1,
        2,
        "delivered",
        (("credit_card", "approved"),),
    ),
    Order(
        1005,
        101,
        18,
        "22:10",
        "cancelled",
        "laptop",
        ((21, 1),),
        1,
        1,
        "pending",
        (("credit_card", "refunded"),),
    ),
    Order(
        1006,
        101,
        5,
        "12:20",
        "shipped",
        "tablet",
        ((5, 1), (24, 2)),
        2,
        2,
        "in_transit",
        (("credit_card", "approved"),),
    ),
    # Others
    Order(
        1007,
        102,
        100,
        "18:00",
        "delivered",
        "laptop",
        ((3, 1), (7, 1)),
        1,
        3,
        "delivered",
        (("bank_account", "approved"),),
    ),
    Order(
        1008,
        102,
        25,
        "08:30",
        "delivered",
        "phone",
        ((8, 1), (20, 1), (24, 1)),
        2,
        3,
        "delivered",
        (("credit_card", "approved"),),
    ),
    Order(
        1009,
        103,
        60,
        "16:45",
        "delivered",
        "phone",
        ((2, 1), (24, 1)),
        1,
        4,
        "delivered",
        (("credit_card", "approved"),),
    ),
    Order(
        1010,
        103,
        12,
        "11:10",
        "shipped",
        "laptop",
        ((10, 1), (15, 1), (20, 1)),
        3,
        4,
        "in_transit",
        (("credit_card", "approved"),),
    ),
    Order(
        1011,
        104,
        300,
        "19:25",
        "delivered",
        "laptop",
        ((8, 1), (1, 1)),
        2,
        5,
        "delivered",
        (("credit_card", "approved"),),
    ),
    Order(
        1012,
        104,
        9,
        "13:55",
        "placed",
        "tablet",
        ((1, 1), (20, 1), (23, 1)),
        1,
        5,
        "pending",
        (("bank_account", "approved"),),
    ),
    Order(
        1013,
        105,
        33,
        "21:30",
        "delivered",
        "phone",
        ((18, 1), (11, 1), (26, 1)),
        1,
        6,
        "delivered",
        (("credit_card", "approved"),),
    ),
    Order(
        1014,
        105,
        2,
        "07:50",
        "placed",
        "phone",
        ((9, 1), (24, 1)),
        1,
        6,
        "pending",
        (("credit_card", "approved"),),
    ),
]


@dataclass(frozen=True)
class Return:
    order_id: int
    variant_id: int
    quantity: int
    return_type: str  # refund | exchange
    status: str
    exchange_variant_id: int | None
    days_ago: int


RETURNS: list[Return] = [
    Return(1003, 12, 1, "refund", "completed", None, 68),
    Return(1004, 16, 1, "exchange", "in_transit", 17, 35),
    Return(1008, 24, 1, "refund", "requested", None, 20),
]


@dataclass(frozen=True)
class OpenCart:
    """A cart that did not become an order."""

    cart_id: int
    user_id: int
    status: str  # active | abandoned
    device: str
    created_days_ago: int
    updated_ago: timedelta
    items: tuple[tuple[int, int], ...]  # (variant_id, quantity)


OPEN_CARTS: list[OpenCart] = [
    OpenCart(2001, 101, "active", "tablet", 3, timedelta(hours=3), ((28, 1), (13, 2))),
    OpenCart(2002, 102, "active", "laptop", 8, timedelta(days=6), ((14, 1),)),
    OpenCart(2003, 103, "active", "phone", 40, timedelta(days=20), ((6, 1), (21, 1))),
    OpenCart(2004, 106, "active", "laptop", 1, timedelta(hours=12), ((4, 1), (19, 1))),
    OpenCart(
        2005, 105, "active", "phone", 1, timedelta(days=1), ()
    ),  # active but empty
    OpenCart(2006, 104, "abandoned", "phone", 70, timedelta(days=65), ((9, 1),)),
    OpenCart(2007, 106, "abandoned", "tablet", 50, timedelta(days=45), ((17, 1),)),
]

# (session_id, user_id, device, logged in N minutes ago)
SESSIONS: list[tuple[str, int, str, int]] = [
    ("sess-a1f3", 101, "tablet", 10),
    ("sess-b7c9", 101, "laptop", 25),
    ("sess-c2d8", 102, "laptop", 5),
]

# --------------------------------------------------------------------------- behavior events

# Sarah's product views: (days_ago, "HH:MM", product_id, duration_seconds)
SARAH_VIEWS: list[tuple[int, str, int, int]] = [
    (250, "15:10", 504, 95),
    (210, "09:30", 503, 40),
    (150, "21:15", 502, 120),
    (90, "13:05", 506, 60),
    (60, "08:45", 507, 75),
    (45, "19:20", 505, 30),
    (30, "22:40", 502, 150),
    (20, "10:10", 509, 45),
    (10, "17:35", 511, 20),
    (6, "20:50", 502, 200),
    (3, "11:25", 508, 55),
    (2, "09:05", 502, 180),
    (1, "13:40", 501, 90),
]
# Sarah's searches: (days_ago, "HH:MM", search_term, results_count)
SARAH_SEARCHES: list[tuple[int, str, str, int]] = [
    (1, "13:30", "wireless headphones", 14),
    (2, "09:15", "blue dress", 9),
    (3, "02:10", "wireless headphones", 14),
    (6, "20:40", "blue dress", 9),
    (10, "07:45", "linen shirt", 4),
    (15, "21:05", "blue dress", 8),
    (25, "16:20", "ceramic vase", 6),
    (28, "23:50", "scarf", 3),
    (45, "12:00", "summer dress", 11),
    (60, "18:30", "headphones", 22),
]
# Total product views per product (Sarah plus the others). Product 510 is never viewed.
TOTAL_VIEWS: dict[int, int] = {
    501: 9,
    502: 12,
    503: 4,
    504: 6,
    505: 7,
    506: 5,
    507: 3,
    508: 8,
    509: 2,
    511: 10,
    512: 1,
}
OTHER_SEARCH_TERMS: list[str] = [
    "headphones",
    "denim jacket",
    "candle",
    "vase",
    "silk scarf",
    "earbuds",
    "lamp",
    "dress",
]
RANDOM_SEED = 42


# --------------------------------------------------------------------------- build


@dataclass
class Fixture:
    """The fixture resolved to rows and documents, ready for the writer."""

    tables: dict[str, list[Row]] = field(default_factory=dict)  # in foreign-key order
    collections: dict[str, list[Document]] = field(default_factory=dict)
    sessions: list[Document] = field(default_factory=list)


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def build(now: datetime) -> Fixture:
    """Resolve every relative timestamp against `now` (timezone-aware) and return all rows."""
    today: date = now.astimezone(timezone.utc).date()

    def at(days_ago: int, hhmm: str = "12:00") -> datetime:
        """N days ago at HH:MM, UTC."""
        hour, minute = map(int, hhmm.split(":"))
        return datetime.combine(
            today - timedelta(days=days_ago), time(hour, minute), tzinfo=timezone.utc
        )

    fx = Fixture()
    t = fx.tables

    t["categories"] = [
        {"category_id": cid, "category_name": name} for cid, name in CATEGORIES.items()
    ]
    t["products"] = [
        {
            "product_id": p.product_id,
            "category_id": p.category_id,
            "name": p.name,
            "base_price": p.base_price,
            "restocking_fee_pct": p.restocking_fee_pct,
        }
        for p in PRODUCTS
    ]
    t["product_variants"] = [
        {
            "variant_id": v.variant_id,
            "product_id": v.product_id,
            "sku": f"{v.product_id}-{(v.color or 'NA')[:3].upper()}"
            + (f"-{v.size}" if v.size else ""),
            "size": v.size,
            "color": v.color,
            "stock_quantity": v.stock_quantity,
        }
        for v in VARIANTS
    ]
    t["shipping_options"] = [
        {"shipping_option_id": sid, "name": name, "fee": fee, "estimated_days": days}
        for sid, (name, fee, days) in SHIPPING_OPTIONS.items()
    ]
    t["users"] = [
        {
            "user_id": uid,
            "name": name,
            "email": email,
            "password_hash": PASSWORD_HASH,
            "created_at": at(days, "09:00"),
        }
        for uid, (name, email, days) in USERS.items()
    ]
    t["addresses"] = [
        {
            "address_id": aid,
            "user_id": uid,
            "line1": line1,
            "city": city,
            "state": state,
            "postal_code": postal,
            "country": country,
        }
        for aid, (uid, line1, city, state, postal, country) in ADDRESSES.items()
    ]

    carts: list[Row] = []
    cart_items: list[Row] = []
    orders: list[Row] = []
    order_items: list[Row] = []
    payments: list[Row] = []
    shipments: list[Row] = []
    order_item_ids: dict[
        tuple[int, int], tuple[int, Decimal]
    ] = {}  # (order_id, variant_id) -> (id, unit price)

    def add_cart_items(cart_id: int, items: tuple[tuple[int, int], ...]) -> None:
        for variant_id, quantity in items:
            cart_items.append(
                {
                    "cart_item_id": len(cart_items) + 1,
                    "cart_id": cart_id,
                    "variant_id": variant_id,
                    "quantity": quantity,
                }
            )

    # Every order comes from a converted cart (orders.cart_id is required and unique): cart 3001 -> order 1001.
    for o in ORDERS:
        cart_id = 3000 + (o.order_id - 1000)
        ordered_at = at(o.days_ago, o.at)
        carts.append(
            {
                "cart_id": cart_id,
                "user_id": o.user_id,
                "status": "converted",
                "last_device": o.device,
                "created_at": ordered_at - timedelta(days=1),
                "updated_at": ordered_at,
            }
        )
        add_cart_items(cart_id, o.items)

        subtotal = Decimal("0")
        for variant_id, quantity in o.items:
            unit_price = PRODUCT_BY_ID[VARIANT_BY_ID[variant_id].product_id].base_price
            subtotal += unit_price * quantity
            order_item_id = len(order_items) + 1
            order_items.append(
                {
                    "order_item_id": order_item_id,
                    "order_id": o.order_id,
                    "variant_id": variant_id,
                    "quantity": quantity,
                    "unit_price": unit_price,
                }
            )
            order_item_ids[(o.order_id, variant_id)] = (order_item_id, unit_price)

        name, fee, estimated_days = SHIPPING_OPTIONS[o.shipping_option_id]
        tax = money(subtotal * TAX_RATE)
        total = money(subtotal + tax + fee)
        orders.append(
            {
                "order_id": o.order_id,
                "user_id": o.user_id,
                "cart_id": cart_id,
                "order_date": ordered_at,
                "status": o.status,
                "tax_amount": tax,
                "shipping_fee": fee,
                "total_amount": total,
            }
        )

        for attempt, (method, status) in enumerate(o.payments, start=1):
            payments.append(
                {
                    "payment_id": len(payments) + 1,
                    "order_id": o.order_id,
                    "payment_method": method,
                    "provider_token": f"tok_{o.order_id}_{attempt}",
                    "amount": total,
                    "status": status,
                    "created_at": ordered_at + timedelta(minutes=attempt - 1),
                }
            )

        ship_date = ordered_at.date() + timedelta(days=1)
        shipments.append(
            {
                "shipment_id": len(shipments) + 1,
                "order_id": o.order_id,
                "shipping_option_id": o.shipping_option_id,
                "address_id": o.address_id,
                "tracking_number": (
                    None
                    if o.shipment_status == "pending"
                    else f"1Z{o.order_id}{o.shipping_option_id}US"
                ),
                "status": o.shipment_status,
                "expected_ship_date": ship_date,
                "expected_delivery_date": ship_date + timedelta(days=estimated_days),
            }
        )

    for c in OPEN_CARTS:
        carts.append(
            {
                "cart_id": c.cart_id,
                "user_id": c.user_id,
                "status": c.status,
                "last_device": c.device,
                "created_at": at(c.created_days_ago, "15:00"),
                "updated_at": now.astimezone(timezone.utc).replace(microsecond=0)
                - c.updated_ago,
            }
        )
        add_cart_items(c.cart_id, c.items)

    returns: list[Row] = []
    for i, r in enumerate(RETURNS, start=1):
        order_item_id, unit_price = order_item_ids[(r.order_id, r.variant_id)]
        pct = PRODUCT_BY_ID[VARIANT_BY_ID[r.variant_id].product_id].restocking_fee_pct
        if r.return_type == "refund":
            restocking_fee = money(unit_price * r.quantity * pct / 100)
            refund_amount: Decimal | None = money(
                unit_price * r.quantity - restocking_fee
            )
        else:
            restocking_fee, refund_amount = Decimal("0.00"), None
        returns.append(
            {
                "return_id": i,
                "order_item_id": order_item_id,
                "quantity": r.quantity,
                "return_type": r.return_type,
                "status": r.status,
                "refund_amount": refund_amount,
                "restocking_fee": restocking_fee,
                "exchange_variant_id": r.exchange_variant_id,
                "requested_at": at(r.days_ago, "10:00"),
            }
        )

    t["carts"] = carts
    t["cart_items"] = cart_items
    t["orders"] = orders
    t["order_items"] = order_items
    t["payments"] = payments
    t["shipments"] = shipments
    t["returns"] = returns

    # MongoDB products: descriptive attributes only (price, size, color and stock live in MySQL).
    fx.collections["products"] = [
        {
            "product_id": p.product_id,
            "name": p.name,
            "category": CATEGORIES[p.category_id],
            "attributes": p.attributes,
        }
        for p in PRODUCTS
    ]
    fx.collections["user_events"] = build_events(at)

    fx.sessions = [
        {
            "session_id": sid,
            "user_id": uid,
            "device": device,
            "login_at": now.astimezone(timezone.utc).replace(microsecond=0)
            - timedelta(minutes=minutes),
        }
        for sid, uid, device, minutes in SESSIONS
    ]
    return fx


def build_events(at: Callable[[int, str], datetime]) -> list[Document]:
    """Sarah's views and searches, the other users' views and searches, clicks, and cart additions."""
    rng = random.Random(
        RANDOM_SEED
    )  # fixed seed: the same "random" events on every run
    others = [uid for uid in USERS if uid != 101]
    raw: list[tuple[datetime, Document]] = []

    def random_time() -> str:
        return f"{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}"

    for days, hhmm, product_id, duration in SARAH_VIEWS:
        raw.append(
            (
                at(days, hhmm),
                {
                    "user_id": 101,
                    "event_type": "product_view",
                    "product_id": product_id,
                    "duration_seconds": duration,
                },
            )
        )
    for days, hhmm, term, results in SARAH_SEARCHES:
        raw.append(
            (
                at(days, hhmm),
                {
                    "user_id": 101,
                    "event_type": "search",
                    "search_term": term,
                    "results_count": results,
                },
            )
        )

    sarah_views: dict[int, int] = defaultdict(int)
    for _, _, product_id, _ in SARAH_VIEWS:
        sarah_views[product_id] += 1
    for product_id, total in TOTAL_VIEWS.items():
        for _ in range(total - sarah_views[product_id]):
            raw.append(
                (
                    at(rng.randint(1, 120), random_time()),
                    {
                        "user_id": rng.choice(others),
                        "event_type": "product_view",
                        "product_id": product_id,
                        "duration_seconds": rng.randint(10, 240),
                    },
                )
            )
    for _ in range(12):
        raw.append(
            (
                at(rng.randint(1, 60), random_time()),
                {
                    "user_id": rng.choice(others),
                    "event_type": "search",
                    "search_term": rng.choice(OTHER_SEARCH_TERMS),
                    "results_count": rng.randint(1, 25),
                },
            )
        )
    # Clicks carry a product_id but are not product page views.
    for _ in range(15):
        raw.append(
            (
                at(rng.randint(1, 90), random_time()),
                {
                    "user_id": rng.choice(list(USERS)),
                    "event_type": "product_click",
                    "product_id": rng.choice(list(TOTAL_VIEWS)),
                    "source": "search_results",
                },
            )
        )
    for c in OPEN_CARTS:
        if c.status == "active":
            for variant_id, quantity in c.items:
                raw.append(
                    (
                        at(c.created_days_ago, "15:00"),
                        {
                            "user_id": c.user_id,
                            "event_type": "cart_add",
                            "product_id": VARIANT_BY_ID[variant_id].product_id,
                            "variant_id": variant_id,
                            "quantity": quantity,
                        },
                    )
                )

    raw.sort(key=lambda pair: pair[0])
    events: list[Document] = []
    for i, (timestamp, event) in enumerate(raw, start=1):
        user_id = int(event["user_id"])
        week = (
            timestamp.date() - date(2000, 1, 3)
        ).days // 7  # one session per user per week
        events.append(
            {
                "event_id": f"fx-evt-{i:04d}",
                "user_id": user_id,
                "session_id": f"fx-sess-{user_id}-{week}",
                "event_type": event["event_type"],
                "timestamp": timestamp,
                **{
                    k: v for k, v in event.items() if k not in ("user_id", "event_type")
                },
            }
        )
    return events
