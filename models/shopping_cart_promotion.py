from .base import Model


class ShoppingCartPromotion(Model):
    _TABLE = "shopping_carts_promotions"
    _IDS = [
        "cart_id",
        "promotion_id",
    ]

    _BINARY = []
    _UNIQUE = []

    _REQUIRED = [
        "cart_id",
        "promotion_id",
        "code",
        "name",
        "condition_type",
        "minimum_order_amount",
        "benefit_type",
        "discount_type",
        "discount_value",
        "discount_amount",
    ]

    _RESTRICTED = [
        "created_at",
        "updated_at",
    ]

    cart_id = Model.field("cart_id")
    promotion_id = Model.field("promotion_id")

    code = Model.field("code")
    name = Model.field("name")

    condition_type = Model.field(
        "condition_type",
        "products",
    )

    minimum_order_amount = Model.field(
        "minimum_order_amount",
        0,
    )

    benefit_type = Model.field(
        "benefit_type",
        "product",
    )

    discount_type = Model.field(
        "discount_type",
        "none",
    )

    discount_value = Model.field(
        "discount_value",
        0,
    )

    discount_amount = Model.field(
        "discount_amount",
        0,
    )

    created_at = Model.field("created_at")
    updated_at = Model.field("updated_at")

    def get_attrs(self):
        return super().get_attrs(ShoppingCartPromotion)

    def __repr__(self):
        return ("ShoppingCartPromotion('{}', '{}')").format(
            self.cart_id,
            self.promotion_id,
        )
