from app.extensions import db


class Product(db.Model):
    __tablename__ = "products"


    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False, index=True)


    stock_quantity = db.Column(db.Integer, nullable=False, default=0)


    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True)

    category = db.relationship("Category", back_populates="products")

    stock_movements = db.relationship("StockMovement", back_populates="product", lazy="select")

    __table_args__ = (
        db.CheckConstraint(
            "price >= 0",
            name="check_product_price_positive"
        ),
        db.CheckConstraint(
            "stock_quantity >= 0",
            name="check_product_stock_non_negative"
        ),
    )