from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Product, Category


product_bp = Blueprint("products", __name__, url_prefix="/api/products")


@product_bp.route("/", methods=["POST"])
def create_product():

    data = request.get_json()


    if not data.get("name") or not data.get("price") or not data.get("category_id"):
        return jsonify({"error": "Name, price and category_id are required"}), 400

    category = Category.query.get_or_404(data["category_id"])

    if not category:
        return jsonify({"error": "Category not found"}), 404

    product = Product(name=data["name"], price=data["price"], category=category)
    
    try:
        db.session.add(product)
        db.session.commit()
        
        

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to create product"}), 500
        
    return {
        "message": "Product created successfully",
        "id": product.id,
        "name": product.name,
        "price": product.price,
        "category_id": product.category_id,
    },201
    
    

@product_bp.route("/", methods=["GET"])
def get_products():

    query = Product.query

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    if page < 1:
        return {"error": "Page must be greater than 0"}, 400

    if per_page < 1:
        return {"error": "Per page must be greater than 0"}, 400

    per_page = min(per_page, 100)

    pagination = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    result = []

    for product in pagination.items:
        result.append({
            "id": product.id,
            "name": product.name,
            "price": float(product.price),
            "category_id": product.category_id,
            "category_name": product.category.name
        })

    return {
        "products": result,
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": pagination.page,
        "has_next": pagination.has_next,
        "has_prev": pagination.has_prev
    }, 200