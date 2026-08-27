

import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.title("Coffee Shop Ordering System")
st.write("Welcome to the Coffee Shop!")


st.header("Add Customer")

name = st.text_input("Customer Name")
email = st.text_input("Email")
phone = st.text_input("Phone (Optional)")

if st.button("Add Customer"):

    if not name or not email:
        st.warning("Please enter both name and email.")

    else:
        customer_data = {
         "name": name,
         "email": email
        }

        if phone:
         customer_data["phone"] = phone

        response = requests.post(
            f"{API_URL}/customers",
            json=customer_data
        )

        if response.status_code in [200, 201]:
            st.success("Customer added successfully!")
        else:
            st.error(response.text)


customers_response = requests.get(
    f"{API_URL}/customers"
)

products_response = requests.get(
    f"{API_URL}/products"
)


if customers_response.status_code == 200:

    customers = customers_response.json()

else:

    customers = []

    st.error("Could not load customers.")

if products_response.status_code == 200:

    products = products_response.json()

else:

    products = []

    st.error("Could not load products.")


st.header("Place Order")

if customers:

    customer_names = [
        customer["name"]
        for customer in customers
    ]

    selected_customer_name = st.selectbox(
        "Select Customer",
        customer_names
    )

    selected_customer = next(
        customer
        for customer in customers
        if customer["name"] == selected_customer_name
    )


    st.subheader("Select Products")

    order_items = []

    total = 0


    for product in products:

        quantity = st.number_input(
            f"{product['name']} - ₹{product['selling_price']}",
            min_value=0,
            step=1,
            key=f"product_{product['id']}"
        )

        if quantity > 0:

            order_items.append({
                "product_id": product["id"],
                "quantity": quantity
            })

            total += (
                product["selling_price"] * quantity
            )


    st.write(
        f"### Total Order Amount: ₹{total}"
    )

    if st.button("Place Order"):

        if not order_items:

            st.warning(
                "Please select at least one product."
            )

        else:

            order_data = {
                "customer_id": selected_customer["id"],
                "items": order_items
            }

            response = requests.post(
                f"{API_URL}/orders",
                json=order_data
            )

            if response.status_code in [200, 201]:

                st.success(
                    "Order placed successfully! 🎉"
                )

            else:

                st.error(
                    f"Order failed: {response.text}"
                )


else:

    st.warning(
        "No customers found. Please add a customer first."
    )


st.header("Dashboard")


dashboard_response = requests.get(
    f"{API_URL}/dashboard"
)


if dashboard_response.status_code == 200:

    dashboard = dashboard_response.json()

    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "Total Orders",
            dashboard["total_orders"]
        )


    with col2:

        st.metric(
            "Total Revenue",
            f"₹{dashboard['total_revenue']}"
        )


    with col3:

        st.metric(
            "Total Profit",
            f"₹{dashboard['total_profit']}"
        )

else:

    st.error(
        "Unable to load dashboard. "
        "Make sure /dashboard exists in FastAPI."
    )