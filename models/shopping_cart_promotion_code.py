from .base import Model


class ShoppingCartPromotionCode(Model):
    _TABLE = "shopping_carts_promotions_codes"
    _IDS = [
        "cart_id",
        "promotion_id",
    ]

    _BINARY = []
    _UNIQUE = []

    _FILTER_LIMIT_DEFAULT = 50

    _REQUIRED = [
        "cart_id",
        "promotion_id",
        "activation_code",
        "created_at",
        "updated_at",
    ]

    _RESTRICTED = [
        "created_at",
        "updated_at",
    ]

    cart_id = Model.field("cart_id")

    promotion_id = Model.field("promotion_id")

    activation_code = Model.field("activation_code")

    created_at = Model.field("created_at")

    updated_at = Model.field("updated_at")

    def get_attrs(self):
        return super().get_attrs(ShoppingCartPromotionCode)

    def __repr__(self):
        return "ShoppingCartPromotionCode('{}', '{}')".format(
            self.cart_id,
            self.promotion_id,
        )
