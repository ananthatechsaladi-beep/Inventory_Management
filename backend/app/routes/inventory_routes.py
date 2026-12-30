from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Product, StockMovement



inventory_bp = Blueprint("inventory", __name__, url_prefix="/api/inventory")


@inventory_bp.route("/<int:product_id>/stock/deduct", methods=["POST"])
def deduct_stock(product_id):

    data = request.get_json()

    if not data:
        return {"error": "Request body is required"}, 400

    quantity = data.get("quantity")

    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        return {"error": "Quantity must be a positive integer"}, 400

    try:
        product = (
            db.session.query(Product)
            .filter(Product.id == product_id)
            .with_for_update()
            .first()
        )

        if not product:
            return {"error": "Product not found"}, 404

        previous_stock = product.stock_quantity

        # Validate available stock
        if previous_stock < quantity:
            return {
                "error": "Insufficient stock",
                "available_stock": previous_stock,
                "requested_quantity": quantity
            }, 409

        new_stock = previous_stock - quantity

        product.stock_quantity = new_stock

        movement = StockMovement(
            product_id=product.id,
            movement_type="OUT",
            quantity=quantity,
            previous_stock=previous_stock,
            new_stock=new_stock
        )

        db.session.add(movement)
        db.session.commit()

        return {
            "message": "Stock deducted successfully",
            "previous_stock": previous_stock,
            "deducted_quantity": quantity,
            "new_stock": new_stock
        }, 200

    except Exception:
        db.session.rollback()
        return {"error": "Unable to deduct stock"}, 500

@inventory_bp.route(
    "/<int:product_id>/history",
    methods=["GET"]
)
def get_stock_history(product_id):

    product = db.session.get(Product, product_id)

    if not product:
        return {"error": "Product not found"}, 404

    movements = (
        StockMovement.query
        .filter_by(product_id=product_id)
        .order_by(StockMovement.created_at.desc())
        .all()
    )

    result = []

    for movement in movements:
        result.append({
            "id": movement.id,
            "movement_type": movement.movement_type,
            "quantity": movement.quantity,
            "previous_stock": movement.previous_stock,
            "new_stock": movement.new_stock,
            "reason": movement.reason,
            "created_at": movement.created_at.isoformat()
        })

    return {
        "product_id": product_id,
        "product_name": product.name,
        "total_movements": len(result),
        "history": result
    }, 200


@inventory_bp.route(
    "/<int:product_id>/reconcile",
    methods=["POST"]
)
def reconcile_stock(product_id):

    data = request.get_json()

    if not data or "physical_stock" not in data:
        return {"error": "Physical stock is required"}, 400

    physical_stock = data["physical_stock"]

    if (
        not isinstance(physical_stock, int)
        or isinstance(physical_stock, bool)
        or physical_stock < 0
    ):
        return {"error": "Physical stock must be a non-negative integer"}, 400

    reason = data.get("reason")

    if not reason:
        return {"error": "Reason is required"}, 400

    try:
        product = (
            Product.query
            .filter_by(id=product_id)
            .with_for_update()
            .first()
        )

        if not product:
            return {"error": "Product not found"}, 404

        previous_stock = product.stock_quantity

        difference = physical_stock - previous_stock

        if difference == 0:
            db.session.rollback()

            return {
                "message": "Stock is already reconciled",
                "current_stock": previous_stock
            }, 200

        product.stock_quantity = physical_stock

        movement = StockMovement(
            product_id=product.id,
            movement_type="ADJUSTMENT",
            quantity=abs(difference),
            previous_stock=previous_stock,
            new_stock=physical_stock,
            reason=reason
        )

        db.session.add(movement)
        db.session.commit()

        return {
            "message": "Inventory reconciled successfully",
            "previous_stock": previous_stock,
            "physical_stock": physical_stock,
            "difference": difference,
            "new_stock": product.stock_quantity
        }, 200

    except Exception:
        db.session.rollback()
        return {"error": "Unable to reconcile inventory"}, 500