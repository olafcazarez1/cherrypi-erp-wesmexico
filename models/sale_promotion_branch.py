from .base import Model


class SalePromotionBranch(Model):
    _TABLE = "sales_promotions_branches"
    _IDS = ["promotion_id", "branch_id"]
    _BINARY = []
    _UNIQUE = []

    _FILTER_LIMIT_DEFAULT = 50

    _REQUIRED = [
        "promotion_id",
        "branch_id",
        "status",
    ]

    _RESTRICTED = [
        "created_at",
        "updated_at",
    ]

    promotion_id = Model.field("promotion_id")
    branch_id = Model.field("branch_id")

    status = Model.field("status", "active")

    created_at = Model.field("created_at")
    updated_at = Model.field("updated_at")

    def get_attrs(self):
        return super().get_attrs(SalePromotionBranch)

    def __repr__(self):
        return "SalePromotionBranch('{}', '{}')".format(
            self.promotion_id,
            self.branch_id,
        )
