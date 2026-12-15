from .base import Model


class SalePromotion(Model):
    _TABLE = "sales_promotions"
    _IDS = ["promotion_id"]
    _BINARY = []
    _UNIQUE = []

    _FILTER_LIMIT_DEFAULT = 50

    CONDITION_PRODUCTS = "products"
    CONDITION_ORDER_AMOUNT = "order_amount"
    CONDITION_NONE = "none"

    BENEFIT_PRODUCT = "product"
    BENEFIT_ORDER_DISCOUNT = "order_discount"

    DISCOUNT_NONE = "none"
    DISCOUNT_PERCENT = "percent"
    DISCOUNT_AMOUNT = "amount"

    ACTIVATION_AUTOMATIC = "automatic"
    ACTIVATION_CODE = "code"
    ACTIVATION_PRODUCTS_AND_CODE = "products_and_code"

    _REQUIRED = [
        "promotion_id",
        "code",
        "name",
        "description",
        "condition_type",
        "minimum_order_amount",
        "benefit_type",
        "discount_type",
        "discount_value",
        "priority",
        "is_stackable",
        "activation_type",
        "activation_code",
        "start_date",
        "end_date",
        "status",
    ]

    _RESTRICTED = [
        "created_at",
        "updated_at",
    ]

    promotion_id = Model.field("promotion_id")

    code = Model.field("code")
    name = Model.field("name")
    description = Model.field("description", "")

    condition_type = Model.field(
        "condition_type",
        CONDITION_PRODUCTS,
    )

    minimum_order_amount = Model.field(
        "minimum_order_amount",
        0,
    )

    benefit_type = Model.field(
        "benefit_type",
        BENEFIT_PRODUCT,
    )

    discount_type = Model.field(
        "discount_type",
        DISCOUNT_NONE,
    )

    discount_value = Model.field(
        "discount_value",
        0,
    )

    priority = Model.field("priority", 0)
    is_stackable = Model.field("is_stackable", 0)

    activation_type = Model.field(
        "activation_type",
        ACTIVATION_AUTOMATIC,
    )

    activation_code = Model.field(
        "activation_code",
        "",
    )

    start_date = Model.field("start_date")
    end_date = Model.field("end_date")

    status = Model.field("status", "active")

    created_at = Model.field("created_at")
    updated_at = Model.field("updated_at")

    def get_attrs(self):
        return super().get_attrs(SalePromotion)

    def __repr__(self):
        return "SalePromotion('{}')".format(self.promotion_id)
