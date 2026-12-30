from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Category



category_bp = Blueprint("categories", __name__, url_prefix="/api/categories")


@category_bp.route("/", methods=["POST"])
def create_category():
    data = request.get_json()

    if not data.get("name"):
        return jsonify({"error": "Name is required"}), 400


    category = Category(name=data["name"], description=data.get("description"))

    try:
        db.session.add(category)
        db.session.commit()


        return {
            "message": "Category created successfully",
            "id": category.id,
            "name": category.name,
        },201


    except Exception:
        db.session.rollback()
        return {"error": "Failed to create category"}, 500




@category_bp.route("/", methods=["GET"])
def get_categories():

    categories = Category.query.all()

    result = []


    for category in categories:
        result.append({
            "id": category.id,
            "name": category.name,
            "description": category.description,
        })

    return {
        "categories": result,
    },200


@category_bp.route("/<int:id>", methods=["GET"])
def get_category(id):

    category = Category.query.get_or_404(id)

    if not category:
        return jsonify({"error": "Category not found"}), 404

    return {
        "id": category.id,
        "name": category.name,
        "description": category.description,
    },200


@category_bp.route("/<int:id>", methods=["PUT"])
def update_category(id):

    category = db.session.get(Category, id)


    if not category:
        return jsonify({"error": "Category not found"}), 404


    data = request.get_json()

    if not data or not data.get("name"):
        return {"error": "Name is required"}, 400

    category.name = data["name"]
    category.description = data.get("description")


    try:
        db.session.commit()

        return {
            "message": "Category updated successfully",
            "id": category.id,
            "name": category.name,
            "description": category.description,
        },200

    except Exception:
        db.session.rollback()
        return {"error": "Failed to update category"}, 500


@category_bp.route("/<int:id>", methods=["DELETE"])
def delete_category(id):

    category = db.session.get(Category, id)

    if not category:
        return jsonify({"error": "Category not found"}), 404

    try:
        db.session.delete(category)
        db.session.commit()

        return {
            "message": "Category deleted successfully",
        },200

    except Exception:
        db.session.rollback()
        return {"error": "Failed to delete category"}, 500