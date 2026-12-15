from .base import Model


class SalePromotionSchedule(Model):
    _TABLE = "sales_promotions_schedules"
    _IDS = ["schedule_id"]

    _BINARY = []
    _UNIQUE = []

    _FILTER_LIMIT_DEFAULT = 100

    _REQUIRED = [
        "schedule_id",
        "promotion_id",
        "day_of_week",
        "start_time",
        "end_time",
        "status",
    ]

    _RESTRICTED = [
        "created_at",
        "updated_at",
    ]

    schedule_id = Model.field("schedule_id")
    promotion_id = Model.field("promotion_id")

    day_of_week = Model.field(
        "day_of_week",
        None,
    )

    start_time = Model.field("start_time")
    end_time = Model.field("end_time")

    status = Model.field("status", "active")

    created_at = Model.field("created_at")
    updated_at = Model.field("updated_at")

    def get_attrs(self):
        return super().get_attrs(SalePromotionSchedule)

    def __repr__(self):
        return "SalePromotionSchedule('{}')".format(self.schedule_id)
