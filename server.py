from fastapi import FastAPI
import mysql.connector
import random
import time

app = FastAPI()

# ----------------------------
# CONNEXION MYSQL
# ----------------------------


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        port=3301,
        user="root",
        password="12345678",
        database="ecommerce",
    )


# ----------------------------
# CREATION D'UNE COMMANDE
# ----------------------------


def create_random_order():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:

        # ----------------------------
        # CHOISIR CLIENT
        # ----------------------------

        cursor.execute("SELECT id FROM customers")
        customers = cursor.fetchall()

        customer = random.choice(customers)
        customer_id = customer["id"]

        # ----------------------------
        # CHOISIR PRODUITS
        # ----------------------------

        cursor.execute("""
            SELECT id, base_price
            FROM products
        """)

        products = cursor.fetchall()

        selected_products = random.sample(products, random.randint(1, 4))

        total_amount = 0

        # ----------------------------
        # CREER ORDER
        # ----------------------------

        cursor.execute(
            """
            INSERT INTO orders (
                customer_id,
                total_amount,
                status
            )
            VALUES (%s, %s, %s)
        """,
            (customer_id, 0, "CONFIRMED"),
        )

        order_id = cursor.lastrowid

        # ----------------------------
        # CREER ORDER ITEMS
        # ----------------------------

        for product in selected_products:

            quantity = random.randint(1, 5)

            unit_price = float(product["base_price"])

            subtotal = quantity * unit_price

            total_amount += subtotal

            cursor.execute(
                """
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    quantity,
                    unit_price
                )
                VALUES (%s, %s, %s, %s)
            """,
                (order_id, product["id"], quantity, unit_price),
            )

        # ----------------------------
        # UPDATE TOTAL
        # ----------------------------

        cursor.execute(
            """
            UPDATE orders
            SET total_amount = %s
            WHERE id = %s
        """,
            (total_amount, order_id),
        )

        conn.commit()

    except Exception as e:

        conn.rollback()
        print("ERROR:", e)

    finally:

        cursor.close()
        conn.close()


# ----------------------------
# ENDPOINTS API
# ----------------------------


@app.get("/")
def home():
    return {"message": "Ecommerce simulator running"}


# ----------------------------


@app.get("/add-order")
def add_order():

    create_random_order()

    return {"message": "1 order created"}


# ----------------------------


@app.get("/simulate")
def simulate(n: int = 10, delay: float = 0.5):

    for _ in range(n):

        create_random_order()

        time.sleep(delay)

    return {"message": f"{n} orders inserted slowly"}


# ----------------------------


@app.get("/burst")
def burst(n: int = 100):

    for _ in range(n):

        create_random_order()

    return {"message": f"{n} orders inserted rapidly"}


# ----------------------------


@app.get("/clear")
def clear():

    conn = get_connection()

    cursor = conn.cursor()

    # IMPORTANT :
    # supprimer enfants avant parents

    cursor.execute("DELETE FROM order_items")
    cursor.execute("DELETE FROM orders")

    conn.commit()

    cursor.close()
    conn.close()

    return {"message": "Orders cleared"}
