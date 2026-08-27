

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import engine, Base, get_db
from models import Customer, Product, Order, OrderItem
from schemas import CustomerCreate, OrderCreate


Base.metadata.create_all(bind=engine)


app = FastAPI(title="Coffee Shop API")


@app.get("/")
def home():
    return {
        "message": "Coffee Shop API is running"
    }


@app.post("/customers")
def create_customer(
    customer: CustomerCreate,
    db: Session = Depends(get_db)
):

    existing_customer = (
        db.query(Customer)
        .filter(Customer.email == customer.email)
        .first()
    )

    if existing_customer:
        raise HTTPException(
            status_code=400,
            detail="Customer with this email already exists"
        )

    new_customer = Customer(
        name=customer.name,
        email=customer.email,
        phone=customer.phone
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return {
        "message": "Customer created successfully",
        "id": new_customer.id,
        "name": new_customer.name,
        "email": new_customer.email,
        "phone": new_customer.phone
    }


@app.get("/customers")
def get_customers(
    db: Session = Depends(get_db)
):

    customers = db.query(Customer).all()

    return [
        {
            "id": customer.id,
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone
        }
        for customer in customers
    ]


@app.get("/customers/{customer_id}")
def get_customer_by_id(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_id)
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return {
        "id": customer.id,
        "name": customer.name,
        "email": customer.email,
        "phone": customer.phone
    }


@app.delete("/customers/{customer_id}")
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_id)
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    existing_order = (
        db.query(Order)
        .filter(Order.customer_id == customer_id)
        .first()
    )

    if existing_order:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete customer because they have existing orders"
        )

    db.delete(customer)
    db.commit()

    return {
        "message": "Customer deleted successfully",
        "customer_id": customer_id
    }


@app.get("/customers/{customer_id}/orders")
def get_customer_order_history(
    customer_id: int,
    db: Session = Depends(get_db)
):

    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_id)
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    orders = (
        db.query(Order)
        .filter(Order.customer_id == customer_id)
        .all()
    )

    return {
        "customer_id": customer.id,
        "customer_name": customer.name,
        "orders": [
            {
                "order_id": order.id,
                "total_amount": order.total_amount,
                "total_profit": order.total_profit,
                "created_at": order.created_at
            }
            for order in orders
        ]
    }


@app.get("/products")
def get_products(
    db: Session = Depends(get_db)
):

    products = db.query(Product).all()

    return [
        {
            "id": product.id,
            "name": product.name,
            "selling_price": product.selling_price,
            "cost_price": product.cost_price
        }
        for product in products
    ]


@app.post("/orders")
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db)
):


    customer = (
        db.query(Customer)
        .filter(
            Customer.id == order_data.customer_id
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )


    total_amount = 0
    total_profit = 0

    order_items = []


    for item in order_data.items:

        product = (
            db.query(Product)
            .filter(
                Product.id == item.product_id
            )
            .first()
        )

        if not product:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found"
            )

        if item.quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail="Quantity must be greater than 0"
            )


        item_total = (
            product.selling_price
            * item.quantity
        )

        item_profit = (
            product.selling_price
            - product.cost_price
        ) * item.quantity


        total_amount += item_total
        total_profit += item_profit


        order_items.append(
            {
                "product": product,
                "quantity": item.quantity
            }
        )


    new_order = Order(
        customer_id=order_data.customer_id,
        total_amount=total_amount,
        total_profit=total_profit
    )

    db.add(new_order)

    db.commit()

    db.refresh(new_order)


    for item in order_items:

        product = item["product"]

        new_item = OrderItem(
            order_id=new_order.id,
            product_id=product.id,
            quantity=item["quantity"],
            selling_price=product.selling_price,
            cost_price=product.cost_price
        )

        db.add(new_item)


    db.commit()


    return {
        "message": "Order created successfully",
        "order_id": new_order.id,
        "customer": customer.name,
        "total_amount": total_amount,
        "total_profit": total_profit
    }

@app.get("/dashboard")
def dashboard(
    db: Session = Depends(get_db)
):

    orders = db.query(Order).all()

    total_orders = len(orders)


    total_revenue = sum(
        order.total_amount
        for order in orders
    )

    total_profit = sum(
        order.total_profit
        for order in orders
    )

    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_profit": total_profit
    }