from .base import Model


class SalePromotionBenefitProduct(Model):
    _TABLE = "sales_promotions_benefit_products"
    _IDS = [
        "promotion_id",
        "product_id",
        "measure_id",
    ]

    _BINARY = []
    _UNIQUE = []

    _FILTER_LIMIT_DEFAULT = 50

    DISCOUNT_PERCENT = "percent"
    DISCOUNT_AMOUNT = "amount"
    DISCOUNT_FIXED_PRICE = "fixed_price"

    _REQUIRED = [
        "promotion_id",
        "product_id",
        "measure_id",
        "quantity",
        "discount_type",
        "discount_value",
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

    discount_type = Model.field(
        "discount_type",
        DISCOUNT_PERCENT,
    )

    discount_value = Model.field(
        "discount_value",
        100,
    )

    status = Model.field("status", "active")

    created_at = Model.field("created_at")
    updated_at = Model.field("updated_at")

    def get_attrs(self):
        return super().get_attrs(SalePromotionBenefitProduct)

    def __repr__(self):
        return ("SalePromotionBenefitProduct" "('{}', '{}', '{}')").format(
            self.promotion_id,
            self.product_id,
            self.measure_id,
        )
