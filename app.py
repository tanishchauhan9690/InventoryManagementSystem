
from flask import Flask, render_template, request, redirect, flash
from db import connect_db

app = Flask(__name__)
app.secret_key = "inventory123"


@app.route("/")
def home():
    conn = connect_db()
    cur = conn.cursor(dictionary=True)

    search = request.args.get("search", "")

    cur.execute(
        "SELECT * FROM products WHERE name LIKE %s",
        ('%' + search + '%',)
    )
    products = cur.fetchall()

    cur.execute("SELECT COUNT(*) AS total FROM products")
    total = cur.fetchone()["total"]

    cur.execute("SELECT SUM(quantity) AS stock FROM products")
    stock = cur.fetchone()["stock"] or 0

    cur.execute("SELECT COUNT(*) AS low FROM products WHERE quantity <= 5")
    low = cur.fetchone()["low"]

    cur.close()
    conn.close()

    return render_template("index.html",
                           products=products,
                           total=total,
                           stock=stock,
                           low=low)


@app.route("/add", methods=["POST"])
def add():
    conn = connect_db()
    cur = conn.cursor()

    try:
        id = int(request.form["id"])
        name = request.form["name"].strip()
        category = request.form["category"].strip()
        price = float(request.form["price"])
        quantity = int(request.form["quantity"])

        if not name or not category or id <= 0 or price < 0 or quantity < 0:
            raise ValueError

        cur.execute("SELECT id FROM products WHERE id=%s", (id,))

        if cur.fetchone():
            flash("Product ID already exists!")
        else:
            cur.execute(
                "INSERT INTO products (id,name,category,price,quantity) VALUES (%s,%s,%s,%s,%s)",
                (id, name, category, price, quantity)
            )

            conn.commit()
            flash("Product Added Successfully!")

    except ValueError:
        flash("Please enter valid product details.")

    cur.close()
    conn.close()

    return redirect("/")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = connect_db()
    cur = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"].strip()
        category = request.form["category"].strip()

        try:
            price = float(request.form["price"])
            quantity = int(request.form["quantity"])

            if not name or not category or price < 0 or quantity < 0:
                raise ValueError

            cur.execute(
                "UPDATE products SET name=%s, category=%s, price=%s, quantity=%s WHERE id=%s",
                (name, category, price, quantity, id)
            )

            conn.commit()
            flash("Product Updated Successfully!")

        except ValueError:
            flash("Enter valid details.")

        cur.close()
        conn.close()
        return redirect("/")

    cur.execute("SELECT * FROM products WHERE id=%s", (id,))
    product = cur.fetchone()

    cur.close()
    conn.close()

    if not product:
        return redirect("/")

    return render_template("edit.html", product=product)


@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("DELETE FROM products WHERE id=%s", (id,))
    conn.commit()

    cur.close()
    conn.close()

    flash("Product Deleted Successfully!")
    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
