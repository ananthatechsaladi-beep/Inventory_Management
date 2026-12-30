from app.extensions import db
from datetime import datetime, timezone



class StockMovement(db.Model):

    __tablename__ = "stock_movements"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
    movement_type = db.Column(db.String(10), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    previous_stock = db.Column(db.Integer, nullable=False)
    new_stock = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=datetime.now(timezone.utc))
    product = db.relationship("Product", back_populates="stock_movements")

    __table_args__ = (
        db.CheckConstraint(
            "quantity > 0",
            name="check_movement_quantity_positive"
        ),
    )


