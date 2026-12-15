from .base import Model


class SaleDocumentPromotion(Model):
    _TABLE = "sales_documents_promotions"

    _IDS = [
        "document_id",
        "promotion_id",
    ]

    _BINARY = []
    _UNIQUE = []

    _FILTER_LIMIT_DEFAULT = 50

    _REQUIRED = [
        "document_id",
        "promotion_id",
        "code",
        "name",
        "activation_type",
        "activation_code",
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

    document_id = Model.field("document_id")
    promotion_id = Model.field("promotion_id")

    code = Model.field("code")
    name = Model.field("name")

    activation_type = Model.field(
        "activation_type",
        "automatic",
    )

    activation_code = Model.field(
        "activation_code",
        "",
    )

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
        return super().get_attrs(SaleDocumentPromotion)

    def __repr__(self):
        return ("SaleDocumentPromotion('{}', '{}')").format(
            self.document_id,
            self.promotion_id,
        )
