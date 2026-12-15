import cherrypy
import pymysql

from datetime import datetime, timezone

from utils.decorators import tools
from utils.query import _OR, Query
from utils.utils import Utils
from utils.convert import Convert

from models.serie import Serie
from models.sale_promotion import SalePromotion
from models.sale_promotion_branch import SalePromotionBranch
from models.sale_promotion_required_product import SalePromotionRequiredProduct
from models.sale_promotion_benefit_product import SalePromotionBenefitProduct
from models.sale_promotion_schedule import SalePromotionSchedule

from models.branch_office import BranchOffice
from models.product import Product
from models.measure import Measure


class MapSalesPromotions(object):

    def init(self, mapper):
        mapper.connect(
            "get_sales_promotions",
            "/catalog/sales-promotions",
            controller=self,
            action="get_sales_promotions",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "get_sale_promotion_by_id",
            "/catalog/sale-promotion/{promotion_id}",
            controller=self,
            action="get_sale_promotion_by_id",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "save_sale_promotion",
            "/catalog/sale-promotion/{promotion_id}",
            controller=self,
            action="save_sale_promotion",
            conditions=dict(method=["POST", "OPTIONS"]),
        )

        mapper.connect(
            "delete_sale_promotion",
            "/catalog/sale-promotion/{promotion_id}",
            controller=self,
            action="delete_sale_promotion",
            conditions=dict(method=["DELETE", "OPTIONS"]),
        )

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_sales_promotions(self, **kwargs):
        result = {
            "results": [],
            "total_rows": 0,
        }

        offset = kwargs.get("offset", 0)
        limit = kwargs.get("limit", 50)
        look_for = kwargs.get("look_for", "")
        filters = kwargs.get("filters", "[]")
        sort = kwargs.get("sort", ["-code", "name"])

        criterias = [
            _OR(
                {"code": look_for, "op": "like"},
                {"name": look_for, "op": "like"},
                {"description": look_for, "op": "like"},
            ),
        ]

        criterias = criterias + Utils().convert_filters(
            filters,
            force_status=True,
        )

        query = Query(model=SalePromotion())
        query.where(*criterias)
        query.limit(limit)
        query.offset(offset)
        query.order_by(sort)

        result["results"] = query.all(collection=False)
        result["total_rows"] = query.count()

        for item in result["results"]:
            condition_type = item.get(
                "condition_type",
                SalePromotion.CONDITION_PRODUCTS,
            )

            benefit_type = item.get(
                "benefit_type",
                SalePromotion.BENEFIT_PRODUCT,
            )

            discount_type = item.get(
                "discount_type",
                SalePromotion.DISCOUNT_NONE,
            )

            item["condition_type_label"] = self.__condition_type_label(condition_type)

            item["benefit_type_label"] = self.__benefit_type_label(benefit_type)

            item["discount_type_label"] = self.__discount_type_label(discount_type)

        return result

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_sale_promotion_by_id(self, **kwargs):
        promotion_id = kwargs.get("promotion_id", None)

        promotion = SalePromotion().where({"promotion_id": promotion_id}).one_or_none()

        if promotion is None:
            raise cherrypy.HTTPError(404, "Not Found")

        promotion = promotion.as_dict()

        promotion["branches"] = self.__get_branches(promotion_id)
        promotion["schedules"] = self.__get_schedules(promotion_id)
        promotion["required_products"] = self.__get_products(
            model=SalePromotionRequiredProduct(),
            promotion_id=promotion_id,
        )
        promotion["benefit_products"] = self.__get_products(
            model=SalePromotionBenefitProduct(),
            promotion_id=promotion_id,
        )

        return promotion

    def __get_branches(self, promotion_id):
        result = []

        rows = (
            SalePromotionBranch()
            .where(
                {"promotion_id": promotion_id},
                {"status": "active"},
            )
            .all(collection=False)
        )

        for item in rows:
            branch = BranchOffice().where({"branch_id": item["branch_id"]}).one_or_none()

            if branch is not None:
                item["branch"] = branch.as_dict()

            result.append(item)

        return result

    def __get_schedules(self, promotion_id):
        rows = (
            SalePromotionSchedule()
            .where(
                {
                    "promotion_id": promotion_id,
                },
                {
                    "status": "active",
                },
            )
            .order_by(
                [
                    "day_of_week",
                    "start_time",
                ]
            )
            .all(
                collection=False,
            )
        )

        result = []

        for item in rows:
            item["start_time"] = Convert().seconds2time(item.get("start_time", 0))

            item["end_time"] = Convert().seconds2time(item.get("end_time", 0))

            result.append(item)

        return result

    def __get_products(self, model, promotion_id):
        result = []

        rows = model.where(
            {"promotion_id": promotion_id},
            {"status": "active"},
        ).all(collection=False)

        for item in rows:
            product = Product().where({"product_id": item["product_id"]}).one_or_none()

            measure = Measure().where({"measure_id": item["measure_id"]}).one_or_none()

            if product is not None:
                item["product"] = product.as_dict()

            if measure is not None:
                item["measure"] = measure.as_dict()

            result.append(item)

        return result

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    @tools.validate_body_params(
        [
            "promotion_id",
            "name",
            "start_date",
            "end_date",
            "status",
        ]
    )
    def save_sale_promotion(self, **kwargs):
        body = cherrypy.request.json

        promotion_id = kwargs.get("promotion_id", None)

        conn = SalePromotion().get_connection()

        promotion = SalePromotion().where({"promotion_id": promotion_id}).one_or_none(conn=conn)

        try:
            conn.begin(conn=conn)

            is_new = False

            if promotion is None:
                is_new = True

                promotion = SalePromotion()
                promotion.created_at = datetime.now(timezone.utc).replace(tzinfo=None)

                body["promotion_id"] = promotion_id
                body["code"] = Serie.generate(
                    reference="sales_promotions",
                    key="sales_promotions",
                    conn=conn,
                )

            body["promotion_id"] = promotion_id

            branches = body.pop("branches", [])
            schedules = body.pop("schedules", [])
            required_products = body.pop("required_products", [])
            benefit_products = body.pop("benefit_products", [])

            required_products, benefit_products = self.__normalize_body(
                body=body,
                required_products=required_products,
                benefit_products=benefit_products,
            )

            self.__validate_body(
                body=body,
                branches=branches,
                required_products=required_products,
                benefit_products=benefit_products,
                schedules=schedules,
            )

            promotion.set_attrs(
                body,
                validate_unknown=False,
                ignore_restricted=True,
            )

            promotion.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

            if is_new:
                promotion.insert(conn=conn)
            else:
                promotion.update(conn=conn)

            self.__save_branches(
                promotion_id=promotion_id,
                branches=branches,
                conn=conn,
            )

            self.__save_schedules(
                promotion_id=promotion_id,
                schedules=schedules,
                conn=conn,
            )

            self.__save_required_products(
                promotion_id=promotion_id,
                products=required_products,
                conn=conn,
            )

            self.__save_benefit_products(
                promotion_id=promotion_id,
                products=benefit_products,
                conn=conn,
            )

            conn.commit(conn=conn)

        except pymysql.err.IntegrityError as e:
            conn.rollback(conn=conn)
            raise cherrypy.HTTPError(409, str(e))

        except cherrypy.HTTPError:
            conn.rollback(conn=conn)
            raise

        except Exception as e:
            conn.rollback(conn=conn)
            raise cherrypy.HTTPError(
                500,
                "Problem saving data: {}".format(str(e)),
            )

        return promotion.as_dict()

    def __save_branches(self, promotion_id, branches, conn):
        sql = """
            UPDATE `{table}`
            SET
                `status` = 'inactive',
                `updated_at` = UTC_TIMESTAMP()
            WHERE
                `promotion_id` = %s
        """.format(table=SalePromotionBranch()._TABLE)

        conn.execute(sql, promotion_id, connection=None)

        for item in branches:
            branch = (
                SalePromotionBranch()
                .where(
                    {"promotion_id": promotion_id},
                    {"branch_id": item["branch_id"]},
                )
                .one_or_none(conn=conn)
            )

            if branch is None:
                branch = SalePromotionBranch()
                branch.created_at = datetime.now(timezone.utc).replace(tzinfo=None)

            item["promotion_id"] = promotion_id
            item["status"] = "active"

            branch.set_attrs(
                item,
                validate_unknown=False,
                ignore_restricted=True,
            )

            branch.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            branch.update_or_insert(conn=conn)

    def __save_schedules(
        self,
        promotion_id,
        schedules,
        conn,
    ):
        sql = """
            UPDATE `{table}`
            SET
                `status` = 'inactive',
                `updated_at` = UTC_TIMESTAMP()
            WHERE
                `promotion_id` = %s
        """.format(table=SalePromotionSchedule()._TABLE)

        conn.execute(
            sql,
            promotion_id,
            connection=None,
        )

        for item in schedules:
            schedule_id = item.get("schedule_id")

            if not schedule_id:
                raise cherrypy.HTTPError(
                    400,
                    "El identificador del horario es requerido.",
                )

            schedule = (
                SalePromotionSchedule()
                .where(
                    {
                        "schedule_id": schedule_id,
                    }
                )
                .one_or_none(conn=conn)
            )

            if schedule is None:
                schedule = SalePromotionSchedule()

                schedule.schedule_id = schedule_id

                schedule.created_at = datetime.now(timezone.utc).replace(tzinfo=None)

            schedule.promotion_id = promotion_id

            schedule.day_of_week = item.get("day_of_week")

            schedule.start_time = item.get("start_time")

            schedule.end_time = item.get("end_time")

            schedule.status = "active"

            schedule.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

            schedule.update_or_insert(conn=conn)

    def __save_required_products(self, promotion_id, products, conn):
        self.__save_products(
            promotion_id=promotion_id,
            products=products,
            model=SalePromotionRequiredProduct(),
            conn=conn,
        )

    def __save_benefit_products(self, promotion_id, products, conn):
        self.__save_products(
            promotion_id=promotion_id,
            products=products,
            model=SalePromotionBenefitProduct(),
            conn=conn,
        )

    def __save_products(self, promotion_id, products, model, conn):
        sql = """
            UPDATE `{table}`
            SET
                `status` = 'inactive',
                `updated_at` = UTC_TIMESTAMP()
            WHERE
                `promotion_id` = %s
        """.format(table=model._TABLE)

        conn.execute(sql, promotion_id, connection=None)

        for item in products:
            row = (
                model.__class__()
                .where(
                    {"promotion_id": promotion_id},
                    {"product_id": item["product_id"]},
                    {"measure_id": item["measure_id"]},
                )
                .one_or_none(conn=conn)
            )

            if row is None:
                row = model.__class__()
                row.created_at = datetime.now(timezone.utc).replace(tzinfo=None)

            item["promotion_id"] = promotion_id
            item["status"] = "active"

            row.set_attrs(
                item,
                validate_unknown=False,
                ignore_restricted=True,
            )

            row.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            row.update_or_insert(conn=conn)

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def delete_sale_promotion(self, **kwargs):
        promotion_id = kwargs.get("promotion_id", None)

        promotion = SalePromotion().where({"promotion_id": promotion_id}).one_or_none()

        if promotion is None:
            raise cherrypy.HTTPError(404, "Not Found")

        promotion.status = "inactive"
        promotion.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
        promotion.update()

        return {}

    def __validate_body(
        self,
        body,
        branches,
        required_products,
        benefit_products,
        schedules,
    ):
        condition_type = body.get(
            "condition_type",
            SalePromotion.CONDITION_PRODUCTS,
        )

        minimum_order_amount = self.__to_float(
            body.get("minimum_order_amount"),
        )

        benefit_type = body.get(
            "benefit_type",
            SalePromotion.BENEFIT_PRODUCT,
        )

        discount_type = body.get(
            "discount_type",
            SalePromotion.DISCOUNT_NONE,
        )

        discount_value = self.__to_float(
            body.get("discount_value"),
        )

        activation_type = body.get(
            "activation_type",
            SalePromotion.ACTIVATION_AUTOMATIC,
        )

        activation_code = str(body.get("activation_code") or "").strip()

        start_date = body.get("start_date")
        end_date = body.get("end_date")

        valid_condition_types = {
            SalePromotion.CONDITION_PRODUCTS,
            SalePromotion.CONDITION_ORDER_AMOUNT,
            SalePromotion.CONDITION_NONE,
        }

        valid_benefit_types = {
            SalePromotion.BENEFIT_PRODUCT,
            SalePromotion.BENEFIT_ORDER_DISCOUNT,
        }

        valid_activation_types = {
            SalePromotion.ACTIVATION_AUTOMATIC,
            SalePromotion.ACTIVATION_CODE,
        }

        if condition_type not in valid_condition_types:
            raise cherrypy.HTTPError(
                400,
                "El tipo de condición no es válido.",
            )

        if benefit_type not in valid_benefit_types:
            raise cherrypy.HTTPError(
                400,
                "El tipo de beneficio no es válido.",
            )

        if activation_type not in valid_activation_types:
            raise cherrypy.HTTPError(
                400,
                "El tipo de activación no es válido.",
            )

        if len(branches) <= 0:
            raise cherrypy.HTTPError(
                400,
                "Debe seleccionar al menos una sucursal.",
            )

        if condition_type == SalePromotion.CONDITION_PRODUCTS:
            if len(required_products) <= 0:
                raise cherrypy.HTTPError(
                    400,
                    "Debe agregar al menos un producto requerido.",
                )

            self.__validate_required_products(required_products)

        if condition_type == SalePromotion.CONDITION_ORDER_AMOUNT:
            if minimum_order_amount <= 0:
                raise cherrypy.HTTPError(
                    400,
                    ("El importe mínimo de compra debe ser " "mayor a 0."),
                )

        if benefit_type == SalePromotion.BENEFIT_PRODUCT:
            if len(benefit_products) <= 0:
                raise cherrypy.HTTPError(
                    400,
                    "Debe agregar al menos un producto de beneficio.",
                )

            self.__validate_benefit_products(benefit_products)

        if benefit_type == SalePromotion.BENEFIT_ORDER_DISCOUNT:
            self.__validate_order_discount(
                discount_type=discount_type,
                discount_value=discount_value,
            )

        if activation_type == SalePromotion.ACTIVATION_CODE:
            if not activation_code:
                raise cherrypy.HTTPError(
                    400,
                    "Capture el código de activación.",
                )

        if start_date and end_date and start_date > end_date:
            raise cherrypy.HTTPError(
                400,
                "La fecha de inicio no puede ser mayor a la fecha fin.",
            )

        self.__validate_schedules(schedules)

    def __validate_schedules(self, schedules):
        normalized = []

        for item in schedules:
            schedule_id = item.get("schedule_id")

            day_of_week = item.get("day_of_week")

            start_time = str(item.get("start_time") or "").strip()

            end_time = str(item.get("end_time") or "").strip()

            if not schedule_id:
                raise cherrypy.HTTPError(
                    400,
                    "El identificador del horario es requerido.",
                )

            if not start_time:
                raise cherrypy.HTTPError(
                    400,
                    "Capture la hora de inicio.",
                )

            if not end_time:
                raise cherrypy.HTTPError(
                    400,
                    "Capture la hora fin.",
                )

            if start_time >= end_time:
                raise cherrypy.HTTPError(
                    400,
                    ("La hora de inicio debe ser " "menor a la hora fin."),
                )

            if day_of_week in (
                "",
                None,
            ):
                day_of_week = None

            else:
                try:
                    day_of_week = int(day_of_week)

                except (TypeError, ValueError):
                    raise cherrypy.HTTPError(
                        400,
                        "El día de la semana no es válido.",
                    )

                if day_of_week not in range(0, 7):
                    raise cherrypy.HTTPError(
                        400,
                        "El día de la semana no es válido.",
                    )

            normalized.append(
                {
                    "schedule_id": schedule_id,
                    "day_of_week": day_of_week,
                    "start_time": start_time,
                    "end_time": end_time,
                }
            )

            # Keep the normalized value for saving.
            item["day_of_week"] = day_of_week
            item["start_time"] = start_time
            item["end_time"] = end_time

        for index, current in enumerate(normalized):
            for other in normalized[index + 1 :]:
                same_applicable_day = (
                    current["day_of_week"] is None
                    or other["day_of_week"] is None
                    or current["day_of_week"] == other["day_of_week"]
                )

                if not same_applicable_day:
                    continue

                overlaps = current["start_time"] < other["end_time"] and other["start_time"] < current["end_time"]

                if overlaps:
                    raise cherrypy.HTTPError(
                        400,
                        ("Los horarios de la promoción " "no pueden traslaparse."),
                    )

    def __validate_required_products(self, products):
        for item in products:
            product_id = item.get("product_id")
            measure_id = item.get("measure_id")

            quantity = self.__to_float(
                item.get("quantity"),
            )

            if not product_id:
                raise cherrypy.HTTPError(
                    400,
                    "El producto requerido no es válido.",
                )

            if not measure_id:
                raise cherrypy.HTTPError(
                    400,
                    "La medida del producto requerido no es válida.",
                )

            if quantity <= 0:
                raise cherrypy.HTTPError(
                    400,
                    ("La cantidad del producto requerido " "debe ser mayor a 0."),
                )

    def __validate_benefit_products(self, products):
        valid_discount_types = {
            SalePromotionBenefitProduct.DISCOUNT_PERCENT,
            SalePromotionBenefitProduct.DISCOUNT_AMOUNT,
            SalePromotionBenefitProduct.DISCOUNT_FIXED_PRICE,
        }

        for item in products:
            product_id = item.get("product_id")
            measure_id = item.get("measure_id")

            quantity = self.__to_float(
                item.get("quantity"),
            )

            discount_type = item.get(
                "discount_type",
                SalePromotionBenefitProduct.DISCOUNT_PERCENT,
            )

            discount_value = self.__to_float(
                item.get("discount_value"),
            )

            if not product_id:
                raise cherrypy.HTTPError(
                    400,
                    "El producto de beneficio no es válido.",
                )

            if not measure_id:
                raise cherrypy.HTTPError(
                    400,
                    "La medida del producto de beneficio no es válida.",
                )

            if quantity <= 0:
                raise cherrypy.HTTPError(
                    400,
                    ("La cantidad del producto de beneficio " "debe ser mayor a 0."),
                )

            if discount_type not in valid_discount_types:
                raise cherrypy.HTTPError(
                    400,
                    "El tipo de beneficio del producto no es válido.",
                )

            if discount_type == (SalePromotionBenefitProduct.DISCOUNT_PERCENT):
                if discount_value <= 0 or discount_value > 100:
                    raise cherrypy.HTTPError(
                        400,
                        ("El porcentaje del producto debe ser " "mayor a 0 y menor o igual a 100."),
                    )

            elif discount_type == (SalePromotionBenefitProduct.DISCOUNT_AMOUNT):
                if discount_value <= 0:
                    raise cherrypy.HTTPError(
                        400,
                        ("El importe de descuento del producto " "debe ser mayor a 0."),
                    )

            elif discount_type == (SalePromotionBenefitProduct.DISCOUNT_FIXED_PRICE):
                if discount_value < 0:
                    raise cherrypy.HTTPError(
                        400,
                        ("El precio final del producto no puede " "ser menor a 0."),
                    )

    def __validate_order_discount(
        self,
        discount_type,
        discount_value,
    ):
        valid_discount_types = {
            SalePromotion.DISCOUNT_PERCENT,
            SalePromotion.DISCOUNT_AMOUNT,
        }

        if discount_type not in valid_discount_types:
            raise cherrypy.HTTPError(
                400,
                "Seleccione un tipo de descuento válido.",
            )

        if discount_type == SalePromotion.DISCOUNT_PERCENT:
            if discount_value <= 0 or discount_value > 100:
                raise cherrypy.HTTPError(
                    400,
                    ("El porcentaje de descuento debe ser " "mayor a 0 y menor o igual a 100."),
                )

        if discount_type == SalePromotion.DISCOUNT_AMOUNT:
            if discount_value <= 0:
                raise cherrypy.HTTPError(
                    400,
                    ("El importe de descuento debe ser " "mayor a 0."),
                )

    def __normalize_body(
        self,
        body,
        required_products,
        benefit_products,
    ):
        condition_type = body.get(
            "condition_type",
            SalePromotion.CONDITION_PRODUCTS,
        )

        benefit_type = body.get(
            "benefit_type",
            SalePromotion.BENEFIT_PRODUCT,
        )

        activation_type = body.get(
            "activation_type",
            SalePromotion.ACTIVATION_AUTOMATIC,
        )

        if condition_type == SalePromotion.CONDITION_PRODUCTS:
            body["minimum_order_amount"] = 0

        elif condition_type == SalePromotion.CONDITION_ORDER_AMOUNT:
            required_products = []

        if benefit_type == SalePromotion.BENEFIT_PRODUCT:
            body["discount_type"] = SalePromotion.DISCOUNT_NONE
            body["discount_value"] = 0

        elif benefit_type == SalePromotion.BENEFIT_ORDER_DISCOUNT:
            benefit_products = []

        if activation_type == SalePromotion.ACTIVATION_AUTOMATIC:
            body["activation_code"] = ""

        return required_products, benefit_products

    def __to_float(self, value, default=0):
        try:
            return float(value or default)
        except (TypeError, ValueError):
            raise cherrypy.HTTPError(
                400,
                "Se recibió un valor numérico no válido.",
            )

    def __condition_type_label(self, condition_type):
        labels = {
            SalePromotion.CONDITION_PRODUCTS: ("Productos requeridos"),
            SalePromotion.CONDITION_ORDER_AMOUNT: ("Importe mínimo de compra"),
        }

        return labels.get(
            condition_type,
            condition_type,
        )

    def __benefit_type_label(self, benefit_type):
        labels = {
            SalePromotion.BENEFIT_PRODUCT: "Producto",
            SalePromotion.BENEFIT_ORDER_DISCOUNT: ("Descuento en la orden"),
        }

        return labels.get(
            benefit_type,
            benefit_type,
        )

    def __discount_type_label(self, discount_type):
        labels = {
            SalePromotion.DISCOUNT_NONE: "Sin descuento",
            SalePromotion.DISCOUNT_PERCENT: "Porcentaje",
            SalePromotion.DISCOUNT_AMOUNT: "Importe",
        }

        return labels.get(
            discount_type,
            discount_type,
        )
