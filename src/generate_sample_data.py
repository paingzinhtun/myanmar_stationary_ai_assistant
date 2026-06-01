from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path


RANDOM_SEED = 20260529
PRODUCT_COUNT = 520
CUSTOMER_COUNT = 300
SUPPLIER_COUNT = 15
START_DATE = date(2026, 3, 1)
DAYS_TO_GENERATE = 90


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


CATEGORIES = {
    "Writing": [
        "Ball pen",
        "Gel pen",
        "Pencil",
        "Mechanical pencil",
        "Highlighter",
        "Marker",
        "Whiteboard marker",
        "Correction tape",
    ],
    "Paper": [
        "A4 paper",
        "A5 notebook",
        "B5 notebook",
        "Exercise book",
        "Memo pad",
        "Sticky note",
        "Graph paper",
    ],
    "Office Supplies": [
        "Stapler",
        "Staple pin",
        "Binder clip",
        "Paper clip",
        "Glue stick",
        "Tape dispenser",
        "Scissors",
        "Calculator",
    ],
    "School Supplies": [
        "Ruler",
        "Eraser",
        "Sharpener",
        "Exam pad",
        "Compass",
        "Geometry set",
        "Name label",
    ],
    "Art Supplies": [
        "Art paper",
        "Color pencil",
        "Crayon",
        "Water color",
        "Brush",
        "Sketch book",
        "Poster color",
    ],
    "Filing": [
        "File folder",
        "Clear folder",
        "Ring binder",
        "Envelope",
        "Document tray",
        "Index divider",
    ],
    "Accessories": [
        "Pencil case",
        "ID card holder",
        "Lanyard",
        "Key tag",
        "Desk organizer",
        "Book cover",
    ],
    "Exam Supplies": [
        "Exam pad",
        "Answer sheet folder",
        "2B pencil",
        "Transparent ruler",
        "Clip board",
        "Student card holder",
    ],
    "Printing Supplies": [
        "Ink cartridge",
        "Toner refill",
        "Photo paper",
        "Laminating pouch",
        "Printer ribbon",
        "Receipt roll",
    ],
    "Gift & Packaging": [
        "Gift paper",
        "Gift bag",
        "Ribbon",
        "Wrapping tape",
        "Paper bag",
        "Greeting card",
    ],
}


BRANDS = [
    "Deli",
    "Pilot",
    "Faber-Castell",
    "Pentel",
    "Artline",
    "Horse",
    "Double A",
    "PaperOne",
    "Unicorn",
    "Lucky Star",
    "Mandalay",
    "Yangon Choice",
    "Royal Stationery",
    "Shwe Padauk",
]


UNITS = ["each", "pack", "box", "dozen", "ream", "set", "roll"]
TOWNSHIPS = [
    "Hlaing",
    "Kamayut",
    "Sanchaung",
    "Mayangone",
    "Tamwe",
    "Thingangyun",
    "South Okkalapa",
    "North Dagon",
    "Yankin",
    "Bahan",
    "Mingalar Taung Nyunt",
    "Ahlone",
]
PAYMENT_METHODS = ["cash", "mobile_pay", "bank_transfer", "credit"]
PAYMENT_TERMS = ["cash", "7 days", "14 days", "30 days"]
CUSTOMER_TYPES = ["walk_in", "student", "teacher", "office", "school", "small_business"]
EXPENSE_TYPES = ["rent", "electricity", "transport", "packaging", "staff", "internet", "miscellaneous"]


def write_csv(file_path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with file_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def round_to_50(value: float) -> int:
    return max(50, int(round(value / 50) * 50))


def maybe_dirty_product_name(name: str, index: int) -> str:
    if index % 41 == 0:
        return f" {name}"
    if index % 53 == 0:
        return f"{name}  "
    if index % 67 == 0:
        return name.replace(" ", "  ", 1)
    return name


def maybe_dirty_category(category: str, index: int) -> str:
    if index % 47 == 0:
        return category.lower()
    if index % 59 == 0:
        return f"{category} "
    if index % 71 == 0:
        return category.replace("&", "and")
    return category


def generate_suppliers() -> list[dict]:
    city_choices = ["Yangon", "Mandalay", "Naypyidaw", "Bago", "Mawlamyine"]
    supplier_roots = [
        "Shwe Myanmar",
        "Mandalay Paper",
        "Yangon Stationery",
        "Aung Office Mart",
        "Thiri Trading",
        "Golden Pen",
        "Royal Paper",
        "Hlaing Wholesale",
        "Padauk Supply",
        "Mya Stationery",
        "Lucky School Supply",
        "Asia Office",
        "Nilar Paper House",
        "Future Art Supply",
        "Unity Packaging",
    ]

    return [
        {
            "supplier_id": f"SUP{i:03d}",
            "supplier_name": f"{name} Co.",
            "contact_phone": f"09{random.randint(250000000, 999999999)}",
            "city": random.choice(city_choices),
            "payment_terms": random.choice(PAYMENT_TERMS),
            "lead_time_days": random.randint(2, 12),
        }
        for i, name in enumerate(supplier_roots, start=1)
    ]


def generate_products(suppliers: list[dict]) -> list[dict]:
    products = []
    category_names = list(CATEGORIES.keys())
    colors = ["Blue", "Black", "Red", "Green", "Mixed", "White", "Yellow"]
    sizes = ["Small", "Medium", "Large", "A4", "A5", "B5", "No. 2", "0.5mm", "0.7mm"]

    for i in range(1, PRODUCT_COUNT + 1):
        category = random.choice(category_names)
        base_name = random.choice(CATEGORIES[category])
        brand = random.choice(BRANDS)
        variant = random.choice(colors + sizes)
        unit = random.choice(UNITS)

        # Repeat a few common names on purpose to create duplicate-looking products.
        if i % 64 == 0:
            product_name = f"{base_name} {variant}"
        else:
            product_name = f"{brand} {base_name} {variant}"

        if category == "Printing Supplies":
            cost_price = random.randint(3500, 45000)
        elif unit in {"ream", "box"}:
            cost_price = random.randint(1800, 18000)
        else:
            cost_price = random.randint(150, 6500)

        margin = random.uniform(1.15, 1.65)
        selling_price = round_to_50(cost_price * margin)

        products.append(
            {
                "product_id": f"PRD{i:04d}",
                "product_name": maybe_dirty_product_name(product_name, i),
                "category": maybe_dirty_category(category, i),
                "brand": brand,
                "unit": unit,
                "cost_price": cost_price,
                "selling_price": selling_price,
                "supplier_id": random.choice(suppliers)["supplier_id"],
                "reorder_level": random.randint(5, 80),
                "opening_stock": random.randint(10, 350),
            }
        )

    return products


def generate_customers() -> list[dict]:
    weights = [0.48, 0.18, 0.08, 0.13, 0.06, 0.07]
    return [
        {
            "customer_id": f"CUS{i:04d}",
            "customer_type": random.choices(CUSTOMER_TYPES, weights=weights, k=1)[0],
            "township": random.choice(TOWNSHIPS),
        }
        for i in range(1, CUSTOMER_COUNT + 1)
    ]


def generate_sales(products: list[dict], customers: list[dict]) -> list[dict]:
    sales = []
    sale_number = 1
    product_weights = [random.expovariate(1.3) + 0.2 for _ in products]

    for day_offset in range(DAYS_TO_GENERATE):
        current_date = START_DATE + timedelta(days=day_offset)
        is_weekend = current_date.weekday() >= 5
        line_count = random.randint(45, 85) if is_weekend else random.randint(25, 65)

        for _ in range(line_count):
            product = random.choices(products, weights=product_weights, k=1)[0]
            customer_id = random.choice(customers)["customer_id"]
            if random.random() < 0.025:
                customer_id = ""

            unit_price = int(product["selling_price"])
            if random.random() < 0.08:
                unit_price = round_to_50(unit_price * random.uniform(0.95, 1.05))

            sales.append(
                {
                    "sale_id": f"SAL{sale_number:06d}",
                    "date": current_date.isoformat(),
                    "product_id": product["product_id"],
                    "customer_id": customer_id,
                    "quantity": random.choices([1, 2, 3, 4, 5, 10], weights=[52, 24, 10, 6, 4, 4], k=1)[0],
                    "selling_price": unit_price,
                    "payment_method": random.choices(PAYMENT_METHODS, weights=[65, 22, 8, 5], k=1)[0],
                }
            )
            sale_number += 1

    return sales


def generate_purchases(products: list[dict]) -> list[dict]:
    purchases = []
    purchase_number = 1

    for day_offset in range(0, DAYS_TO_GENERATE, 3):
        current_date = START_DATE + timedelta(days=day_offset)
        for product in random.sample(products, random.randint(8, 18)):
            purchases.append(
                {
                    "purchase_id": f"PUR{purchase_number:05d}",
                    "date": current_date.isoformat(),
                    "product_id": product["product_id"],
                    "supplier_id": product["supplier_id"],
                    "quantity": random.choices([12, 24, 36, 50, 100, 200], weights=[24, 28, 18, 16, 10, 4], k=1)[0],
                    "cost_price": product["cost_price"],
                }
            )
            purchase_number += 1

    return purchases


def generate_expenses() -> list[dict]:
    expenses = []
    expense_number = 1

    for day_offset in range(DAYS_TO_GENERATE):
        current_date = START_DATE + timedelta(days=day_offset)

        if current_date.day == 1:
            monthly_expenses = [
                ("rent", random.randint(450000, 750000), "Monthly shop rent"),
                ("staff", random.randint(350000, 650000), "Monthly assistant salary"),
                ("internet", random.randint(35000, 60000), "Fiber internet bill"),
            ]
            for expense_type, amount, note in monthly_expenses:
                expenses.append(
                    {
                        "expense_id": f"EXP{expense_number:05d}",
                        "date": current_date.isoformat(),
                        "expense_type": expense_type,
                        "amount": amount,
                        "note": note,
                    }
                )
                expense_number += 1

        if random.random() < 0.32:
            expense_type = random.choice(["electricity", "transport", "packaging", "miscellaneous"])
            amount_ranges = {
                "electricity": (12000, 45000),
                "transport": (3000, 25000),
                "packaging": (2000, 18000),
                "miscellaneous": (1000, 30000),
            }
            low, high = amount_ranges[expense_type]
            expenses.append(
                {
                    "expense_id": f"EXP{expense_number:05d}",
                    "date": current_date.isoformat(),
                    "expense_type": expense_type,
                    "amount": random.randint(low, high),
                    "note": f"{expense_type.title()} expense",
                }
            )
            expense_number += 1

    return expenses


def main() -> None:
    random.seed(RANDOM_SEED)
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    suppliers = generate_suppliers()
    products = generate_products(suppliers)
    customers = generate_customers()
    sales = generate_sales(products, customers)
    purchases = generate_purchases(products)
    expenses = generate_expenses()

    write_csv(
        RAW_DATA_DIR / "suppliers.csv",
        suppliers,
        ["supplier_id", "supplier_name", "contact_phone", "city", "payment_terms", "lead_time_days"],
    )
    write_csv(
        RAW_DATA_DIR / "products.csv",
        products,
        [
            "product_id",
            "product_name",
            "category",
            "brand",
            "unit",
            "cost_price",
            "selling_price",
            "supplier_id",
            "reorder_level",
            "opening_stock",
        ],
    )
    write_csv(RAW_DATA_DIR / "customers.csv", customers, ["customer_id", "customer_type", "township"])
    write_csv(
        RAW_DATA_DIR / "sales.csv",
        sales,
        ["sale_id", "date", "product_id", "customer_id", "quantity", "selling_price", "payment_method"],
    )
    write_csv(
        RAW_DATA_DIR / "purchases.csv",
        purchases,
        ["purchase_id", "date", "product_id", "supplier_id", "quantity", "cost_price"],
    )
    write_csv(RAW_DATA_DIR / "expenses.csv", expenses, ["expense_id", "date", "expense_type", "amount", "note"])

    print(f"Success: generated sample CSV files in {RAW_DATA_DIR}")
    print(
        "Rows generated: "
        f"{len(products)} products, {len(suppliers)} suppliers, {len(customers)} customers, "
        f"{len(sales)} sales, {len(purchases)} purchases, {len(expenses)} expenses."
    )


if __name__ == "__main__":
    main()
