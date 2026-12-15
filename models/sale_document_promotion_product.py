from .base import Model


class SaleDocumentPromotionProduct(Model):
    _TABLE = "sales_documents_promotions_products"

    _IDS = [
        "document_id",
        "promotion_id",
        "product_id",
        "measure_id",
        "role",
    ]

    _BINARY = []
    _UNIQUE = []

    _FILTER_LIMIT_DEFAULT = 100

    _REQUIRED = [
        "document_id",
        "promotion_id",
        "product_id",
        "measure_id",
        "role",
        "quantity",
        "price",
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

    product_id = Model.field("product_id")
    measure_id = Model.field("measure_id")

    role = Model.field("role")

    quantity = Model.field("quantity", 0)
    price = Model.field("price", 0)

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
        return super().get_attrs(SaleDocumentPromotionProduct)

    def __repr__(self):
        return ("SaleDocumentPromotionProduct" "('{}', '{}', '{}', '{}', '{}')").format(
            self.document_id,
            self.promotion_id,
            self.product_id,
            self.measure_id,
            self.role,
        )
