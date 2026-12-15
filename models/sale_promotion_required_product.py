from .base import Model


class SalePromotionRequiredProduct(Model):
    _TABLE = "sales_promotions_required_products"
    _IDS = ["promotion_id", "product_id", "measure_id"]
    _BINARY = []
    _UNIQUE = []

    _FILTER_LIMIT_DEFAULT = 50

    _REQUIRED = [
        "promotion_id",
        "product_id",
        "measure_id",
        "quantity",
        "status",
    ]

    _RESTRICTED = [
        "created_at",
        "updated_at",
    ]

    promotion_id = Model.field("promotion_id")
    product_id = Model.field("product_id")
    measure_id = Model.field("measure_id")

    quantity = Model.field("quantity", 1)

    status = Model.field("status", "active")

    created_at = Model.field("created_at")
    updated_at = Model.field("updated_at")

    def get_attrs(self):
        return super().get_attrs(SalePromotionRequiredProduct)

    def __repr__(self):
        return "SalePromotionRequiredProduct('{}', '{}', '{}')".format(
            self.promotion_id,
            self.product_id,
            self.measure_id,
        )
