import logging
import uuid
import json
import cherrypy
import pymysql
import random


from helpers.helper_locality import HelperLocality

from utils.convert import Convert
from utils.decorators import tools
from utils.query import _OR, _AND, Query
from utils.utils import Utils

from datetime import datetime, timedelta, timezone
from models.serie import Serie

from models.document import Document
from models.lodging import Lodging
from models.lodging_amenity import LodgingAmenity
from models.lodging_amenity_assignment import LodgingAmenityAssignment
from models.lodging_reservation import LodgingReservation
from models.lodging_reservation_charge import LodgingReservationCharge
from models.lodging_reservation_payment import LodgingReservationPayment
from models.lodging_reservation_payment_review import LodgingReservationPaymentReview

from helpers.notification import Notification


class MapLodgings(object):

    TYPES = [
        "apartment",
        "studio",
        "house",
        "room",
    ]

    STATUSES = [
        "active",
        "inactive",
    ]

    CURRENCIES = [
        "mxn",
        "usd",
    ]

    def __init__(self):
        pass

    def init(self, mapper=None):

        mapper.connect(
            "get_lodgings",
            "/catalog/lodgings",
            controller=self,
            action="get_lodgings",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodging_by_id",
            "/catalog/lodging/{lodging_id}",
            controller=self,
            action="get_lodging_by_id",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "save_lodging",
            "/catalog/lodging/{lodging_id}",
            controller=self,
            action="save_lodging",
            conditions=dict(method=["POST", "OPTIONS"]),
        )

        mapper.connect(
            "delete_lodging",
            "/catalog/lodging/{lodging_id}",
            controller=self,
            action="delete_lodging",
            conditions=dict(method=["DELETE", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodging_amenities",
            "/catalog/lodging/amenities",
            controller=self,
            action="get_lodging_amenities",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "search_lodgings",
            "/lodgings/search",
            controller=self,
            action="search_lodgings",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodgings_next_availability",
            "/lodgings/next-availability",
            controller=self,
            action="get_lodgings_next_availability",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodgings_destinations",
            "/lodgings/destinations",
            controller=self,
            action="get_lodgings_destinations",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        # Reservation

        mapper.connect(
            "create_lodging_reservation",
            "/lodging-reservation",
            controller=self,
            action="create_lodging_reservation",
            conditions=dict(method=["POST", "OPTIONS"]),
        )

        mapper.connect(
            "patch_lodging_reservation",
            "/lodging-reservation/{reservation_id}",
            controller=self,
            action="patch_lodging_reservation",
            conditions=dict(method=["PATCH", "OPTIONS"]),
        )

        mapper.connect(
            "create_manual_lodging_reservation",
            "/lodging-reservation/manual",
            controller=self,
            action="create_manual_lodging_reservation",
            conditions=dict(method=["POST", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodging_reservations",
            "/lodging-reservations",
            controller=self,
            action="get_lodging_reservations",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodging_reservation",
            "/lodging-reservation/{reservation_id}",
            controller=self,
            action="get_lodging_reservation",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "create_lodging_reservation_payment",
            "/lodging-reservation/{reservation_id}/payment",
            controller=self,
            action="create_lodging_reservation_payment",
            conditions=dict(method=["POST", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodging_reservation_payments",
            "/lodging-reservation/{reservation_id}/payments",
            controller=self,
            action="get_lodging_reservation_payments",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodging_reservation_payment",
            "/lodging-reservation/{reservation_id}/payment/{payment_id}",
            controller=self,
            action="get_lodging_reservation_payment",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "patch_lodging_reservation_payment",
            "/lodging-reservation/{reservation_id}/payment/{payment_id}",
            controller=self,
            action="patch_lodging_reservation_payment",
            conditions=dict(method=["PATCH", "OPTIONS"]),
        )

        mapper.connect(
            "create_lodging_reservation_payment_receipt",
            "/lodging-reservation/{reservation_id}/payment/{payment_id}/receipt",
            controller=self,
            action="create_lodging_reservation_payment_receipt",
            conditions=dict(method=["POST", "OPTIONS"]),
        )

        mapper.connect(
            "get_lodging_reservation_payment_review",
            "/lodging-reservation/payment-review/{review_id}",
            controller=self,
            action="get_lodging_reservation_payment_review",
            conditions=dict(method=["GET", "OPTIONS"]),
        )

        mapper.connect(
            "decide_lodging_reservation_payment_review",
            "/lodging-reservation/payment-review/{review_id}/decision",
            controller=self,
            action="decide_lodging_reservation_payment_review",
            conditions=dict(method=["POST", "OPTIONS"]),
        )

    # -------------------------------------------------------------------------
    # LODGINGS LIST
    # -------------------------------------------------------------------------

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_lodgings(self, **kwargs):

        result = {
            "results": [],
            "total_rows": 0,
        }

        offset = int(kwargs.get("offset", 0))

        limit = int(kwargs.get("limit", 50))

        look_for = str(kwargs.get("look_for", "") or "").strip()

        filters = kwargs.get("filters", "[]")

        criterias = []

        if look_for:

            criterias.append(
                _OR(
                    {"code": look_for, "op": "like"},
                    {"name": look_for, "op": "like"},
                    {"description": look_for, "op": "like"},
                    {"neighborhood": look_for, "op": "like"},
                )
            )

        criterias += Utils().convert_filters(filters, force_status=True)

        query = Query(model=Lodging())

        query.where(*criterias)

        query.limit(limit)

        query.offset(offset)

        query.order_by(["+code"])

        result["results"] = query.all(collection=False)

        result["total_rows"] = query.count()

        if len(result["results"]) == 0:

            cherrypy.response.status = "204 No Content"

            return {}

        return result

    # -------------------------------------------------------------------------
    # GET LODGING
    # -------------------------------------------------------------------------

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_lodging_by_id(self, lodging_id=None, **kwargs):

        conn = Lodging().get_connection()

        lodging = (
            Lodging()
            .where(
                {"lodging_id": lodging_id},
            )
            .one_or_none(conn=conn)
        )

        if lodging is None:
            raise cherrypy.HTTPError(404, "Not Found")

        response = lodging.as_dict()

        response["amenities"] = (
            LodgingAmenity()
            .where(
                {
                    "amenity_id": (
                        LodgingAmenityAssignment()
                        .fields(["amenity_id"])
                        .where({"lodging_id": lodging.lodging_id})
                        .sql(remove_offset_limit=True)
                    ),
                    "op": "in",
                }
            )
            .all(collection=False, conn=conn)
        )

        response["photos"] = (
            Document()
            .where(
                {"parent_id": lodging.lodging_id},
            )
            .all(
                conn=conn,
                collection=False,
            )
        )

        for photo in response["photos"]:
            photo["data"] = json.loads(photo["data"])

        response.update(HelperLocality.get(item=response, conn=conn))

        # ---------------------------------------------------------------------
        # Blocked reservation ranges
        # ---------------------------------------------------------------------

        now = datetime.utcnow()
        today = now.date()

        reservations = (
            LodgingReservation()
            .where(
                {"lodging_id": lodging_id},
                _OR(
                    {"status": "confirmed"},
                    _AND(
                        {"status": "pending_payment"},
                        {
                            "expires_at": now,
                            "op": "gt",
                        },
                    ),
                ),
                {
                    "check_out": today.strftime("%Y-%m-%d"),
                    "op": "gt",
                },
            )
            .order_by(["+check_in"])
            .all(
                collection=False,
                conn=conn,
                ignore_limit=True,
            )
        )

        response["blocked_ranges"] = [
            {
                "check_in": reservation["check_in"],
                "check_out": reservation["check_out"],
            }
            for reservation in reservations
        ]

        return response

    # -------------------------------------------------------------------------
    # SAVE
    # -------------------------------------------------------------------------

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    @tools.validate_body_params(
        [
            "lodging_id",
            "name",
            "type",
            "description",
            "bedrooms",
            "beds",
            "bathrooms",
            "max_occupancy",
            "price_per_night",
            "currency",
            "check_in_time",
            "check_out_time",
            "address_street",
            "address_external_number",
            "address_internal_number",
            "neighborhood",
            "state_id",
            "municipality_id",
            "locality_id",
            "zip",
            "observations",
            "status",
            "amenities",
            "photos",
        ]
    )
    def save_lodging(self, **kwargs):

        body = cherrypy.request.json
        lodging_id = body.get("lodging_id", None)
        amenities = body.pop("amenities", [])
        photos = body.pop("photos", [])

        conn = Lodging().get_connection()

        try:
            conn.begin(conn)

            lodging = Lodging().where({"lodging_id": lodging_id}).one_or_none(conn=conn)

            is_new = False

            if lodging is None:
                is_new = True

                body["code"] = Serie.generate(
                    reference="general",
                    key="lodging",
                    prefix="HSP-",
                    conn=conn,
                )

                lodging = Lodging()
                lodging.created_at = datetime.utcnow()

            lodging.set_attrs(body)
            lodging.updated_at = datetime.utcnow()

            lodging.insert(conn=conn) if is_new else lodging.update(conn=conn)

            # Remove amenities
            sql = ("""
                    DELETE FROM `{table}`
                    WHERE
                        `lodging_id` = %s
                """).format(
                table=LodgingAmenityAssignment()._TABLE,
            )

            args = [lodging_id]
            conn.execute(sql, *args, connection=None)

            # Insert amenities
            for amenity_id in amenities:

                assignment = LodgingAmenityAssignment()

                assignment.lodging_id = lodging_id
                assignment.amenity_id = amenity_id
                assignment.created_at = datetime.utcnow()

                assignment.insert(conn=conn)

            #
            # Remove current gallery photos
            #
            sql = ("""
                    DELETE FROM `{table}`
                    WHERE
                        `source` = %s AND
                        `parent_id` = %s AND
                        `category` = %s AND
                        `subcategory` = %s
                """).format(table=Document()._TABLE)

            conn.execute(sql, "lodging", lodging_id, "photo", "gallery", connection=None)

            #
            # Insert photos
            #
            for photo in photos:

                p_data = json.dumps(photo.pop("data", {}))

                document = Document()
                document.set_attrs(photo)

                #
                # Force lodging ownership.
                #
                document.source = "lodging"
                document.parent_id = lodging_id
                document.category = "photo"
                document.subcategory = "gallery"
                document.data = p_data

                document.status = "active"

                document.created_at = datetime.utcnow()

                document.updated_at = datetime.utcnow()

                document.insert(conn=conn)

            conn.commit(conn)

        except pymysql.err.IntegrityError as error:

            conn.rollback(conn)

            raise cherrypy.HTTPError(409, str(error))

        except Exception as error:

            conn.rollback(conn)

            raise cherrypy.HTTPError(500, str(error))

        return {}

    # -------------------------------------------------------------------------
    # DELETE
    # -------------------------------------------------------------------------

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def delete_lodging(self, lodging_id=None, **kwargs):

        conn = Lodging().get_connection()

        lodging = Lodging().where({"lodging_id": lodging_id}).one_or_none(conn=conn)

        if lodging is None:

            raise cherrypy.HTTPError(404, "Not Found")

        lodging.status = "inactive"

        lodging.updated_at = datetime.utcnow()

        lodging.update(conn=conn)

        return {}

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_lodging_amenities(self, **kwargs):

        offset = kwargs.get("offset", 0)
        limit = kwargs.get("limit", 1000)
        look_for = kwargs.get("look_for", "")
        filters = kwargs.get("filters", "[]")

        result = {
            "results": [],
            "total_rows": 0,
        }

        criterias = [
            _OR(
                {"code": look_for, "op": "like"},
                {"name": look_for, "op": "like"},
            )
        ]

        criterias = criterias + Utils().convert_filters(
            filters,
            force_status=True,
        )

        query = Query(model=LodgingAmenity())

        query.where(*criterias)
        query.limit(limit)
        query.offset(offset)
        query.order_by(["+name"])

        result["results"] = query.all(collection=False)
        result["total_rows"] = query.count()

        if len(result["results"]) == 0:
            cherrypy.response.status = "204 No Content"
            return {}

        return result

    # -------------------------------------------------------------------------
    # LODGINGS SEARCH
    # -------------------------------------------------------------------------

    @tools.cors
    @cherrypy.tools.json_out()
    def search_lodgings(self, **kwargs):

        check_in = str(kwargs.get("check_in", "") or "").strip()

        check_out = str(kwargs.get("check_out", "") or "").strip()

        guests = int(kwargs.get("guests", 1) or 1)

        offset = int(kwargs.get("offset", 0))

        limit = int(kwargs.get("limit", 50))

        filters = kwargs.get(
            "filters",
            "[]",
        )

        # ---------------------------------------------------------------------
        # Amenities
        # ---------------------------------------------------------------------

        amenity_filter = Utils().get_filter(
            filters=filters,
            key="amenities",
        )

        amenities = amenity_filter.get("value", []) if amenity_filter else []

        if isinstance(amenities, str):

            amenity_ids = [item.strip() for item in amenities.split(",") if item.strip()]

        elif isinstance(amenities, list):

            amenity_ids = [str(item).strip() for item in amenities if str(item).strip()]

        else:

            amenity_ids = []

        # ---------------------------------------------------------------------
        # Validate dates
        # ---------------------------------------------------------------------

        if not check_in or not check_out:

            raise cherrypy.HTTPError(
                400,
                "check_in and check_out are required",
            )

        try:

            check_in_date = datetime.strptime(
                check_in,
                "%Y-%m-%d",
            ).date()

            check_out_date = datetime.strptime(
                check_out,
                "%Y-%m-%d",
            ).date()

        except ValueError:

            raise cherrypy.HTTPError(
                400,
                "Invalid date format. Expected YYYY-MM-DD",
            )

        if check_out_date <= check_in_date:

            raise cherrypy.HTTPError(
                400,
                "check_out must be greater than check_in",
            )

        if guests < 1:

            raise cherrypy.HTTPError(
                400,
                "guests must be greater than zero",
            )

        nights = (check_out_date - check_in_date).days

        # ---------------------------------------------------------------------
        # Lodging filters
        # ---------------------------------------------------------------------

        criterias = [
            {
                "max_occupancy": guests,
                "op": "gte",
            },
            {
                "lodging_id": (
                    LodgingReservation()
                    .fields(
                        [
                            "lodging_id",
                        ]
                    )
                    .where(
                        _OR(
                            {"status": "confirmed"},
                            _AND(
                                {"status": "pending_payment"},
                                {
                                    "expires_at": datetime.utcnow(),
                                    "op": "gt",
                                },
                            ),
                        ),
                        {
                            "check_in": check_out,
                            "op": "lt",
                        },
                        {
                            "check_out": check_in,
                            "op": "gt",
                        },
                    )
                    .sql(
                        remove_offset_limit=True,
                    )
                ),
                "op": "not in",
            },
        ]

        criterias = criterias + Utils().convert_filters(
            filters,
            ignore=[
                "amenities",
            ],
            force_status=True,
        )

        query = Query(
            model=Lodging(),
        )

        query.where(*criterias)

        query.limit(limit=limit)
        query.offset(offset=offset)

        query.order_by(
            [
                "+price_per_night",
                "+code",
            ]
        )

        # ---------------------------------------------------------------------
        # Load candidates
        #
        # Pagination is applied after amenities because amenities belong to
        # another table and may reduce the final result set.
        # ---------------------------------------------------------------------

        conn = Lodging().get_connection()
        lodgings = query.all(collection=False, conn=conn)
        total_rows = query.count(conn=conn)

        # ---------------------------------------------------------------------
        # Amenities filtering + response
        # ---------------------------------------------------------------------

        results = []
        for lodging in lodgings:

            lodging_id = lodging["lodging_id"]

            amenities = (
                LodgingAmenity()
                .where(
                    {
                        "amenity_id": (
                            LodgingAmenityAssignment()
                            .fields(
                                [
                                    "amenity_id",
                                ]
                            )
                            .where(
                                {
                                    "lodging_id": lodging_id,
                                },
                            )
                            .sql(remove_offset_limit=True)
                        ),
                        "op": "in",
                    }
                )
                .all(
                    collection=False,
                    conn=conn,
                )
            )

            # ---------------------------------------------------------------------
            # Amenities
            # ---------------------------------------------------------------------

            if amenity_ids:

                assigned_ids = {amenity["amenity_id"] for amenity in amenities}

                if not all(amenity_id in assigned_ids for amenity_id in amenity_ids):

                    continue

            # ---------------------------------------------------------------------
            # Result
            # ---------------------------------------------------------------------

            item = dict(lodging)

            item["nights"] = nights

            item["subtotal"] = (
                float(
                    item.get(
                        "price_per_night",
                        0,
                    )
                    or 0
                )
                * nights
            )

            item["amenities"] = amenities

            item.update(
                HelperLocality.get(
                    item=item,
                    conn=conn,
                )
            )

            results.append(item)

        # ---------------------------------------------------------------------
        # Response
        # ---------------------------------------------------------------------

        if len(results) == 0:

            cherrypy.response.status = "204 No Content"

            return {}

        return {
            "check_in": check_in,
            "check_out": check_out,
            "nights": nights,
            "guests": guests,
            "results": results,
            "total_rows": total_rows,
        }

    # -------------------------------------------------------------------------
    # LODGINGS NEXT AVAILABILITY
    # -------------------------------------------------------------------------

    @tools.cors
    @cherrypy.tools.json_out()
    def get_lodgings_next_availability(self, **kwargs):

        convert = Convert()

        randomize = convert.str2bool(
            kwargs.get("random", False),
        )

        limit = convert.str2int(kwargs.get("limit", 10))
        nights = convert.str2int(kwargs.get("nights", 2))
        days_ahead = convert.str2int(kwargs.get("days_ahead", 90))

        if not isinstance(randomize, bool):
            raise cherrypy.HTTPError(400, "Invalid random parameter")

        for name, value, minimum, maximum in [
            ("limit", limit, 1, 100),
            ("nights", nights, 1, 30),
            ("days_ahead", days_ahead, 1, 365),
        ]:
            if isinstance(value, bool) or not isinstance(value, int) or not minimum <= value <= maximum:
                raise cherrypy.HTTPError(
                    400,
                    "{} must be between {} and {}".format(name, minimum, maximum),
                )

        today = datetime.now(timezone.utc).date()
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        # days_ahead is the maximum check-in offset.
        # Include the full stay for the last possible check-in.
        horizon_end = today + timedelta(days=days_ahead + nights)

        conn = Lodging().get_connection()

        # ---------------------------------------------------------------------
        # Active lodgings
        # ---------------------------------------------------------------------

        query = Query(model=Lodging())

        query.where({"status": "active"})

        if randomize:
            query.order_by_random()
        else:
            query.order_by(["+code"])

        lodgings = query.all(
            collection=False,
            conn=conn,
        )

        # ---------------------------------------------------------------------
        # Blocking reservations
        # ---------------------------------------------------------------------

        reservations = (
            LodgingReservation()
            .where(
                _OR(
                    {"status": "confirmed"},
                    _AND(
                        {"status": "pending_payment"},
                        {
                            "expires_at": now,
                            "op": "gt",
                        },
                    ),
                ),
                {
                    "check_in": horizon_end.strftime("%Y-%m-%d"),
                    "op": "lt",
                },
                {
                    "check_out": today.strftime("%Y-%m-%d"),
                    "op": "gt",
                },
            )
            .all(
                collection=False,
                conn=conn,
                ignore_limit=True,
            )
        )

        # ---------------------------------------------------------------------
        # Group blocked intervals by lodging
        # ---------------------------------------------------------------------

        blocked = {}

        for reservation in reservations:

            lodging_id = reservation["lodging_id"]

            check_in = reservation["check_in"]
            check_out = reservation["check_out"]

            if isinstance(check_in, datetime):
                check_in = check_in.date()
            elif isinstance(check_in, str):
                check_in = datetime.strptime(check_in[:10], "%Y-%m-%d").date()

            if isinstance(check_out, datetime):
                check_out = check_out.date()
            elif isinstance(check_out, str):
                check_out = datetime.strptime(check_out[:10], "%Y-%m-%d").date()

            blocked.setdefault(lodging_id, []).append((check_in, check_out))

        # ---------------------------------------------------------------------
        # Find earliest available stay
        # ---------------------------------------------------------------------

        results = []

        for lodging in lodgings:

            lodging_id = lodging["lodging_id"]

            intervals = sorted(
                blocked.get(lodging_id, []),
                key=lambda item: item[0],
            )

            candidate = today
            last_check_in = today + timedelta(days=days_ahead)

            for start, end in intervals:

                candidate_end = candidate + timedelta(days=nights)

                # The candidate fits before this reservation.
                if candidate_end <= start:
                    break

                # This reservation overlaps the candidate.
                if candidate < end and candidate_end > start:
                    candidate = end

                if candidate > last_check_in:
                    break

            if candidate > last_check_in:
                continue

            check_out = candidate + timedelta(days=nights)

            item = dict(lodging)

            item["check_in"] = candidate.strftime("%Y-%m-%d")
            item["check_out"] = check_out.strftime("%Y-%m-%d")
            item["nights"] = nights
            item["available"] = True

            item["subtotal"] = float(item.get("price_per_night", 0) or 0) * nights

            results.append(item)

        # ---------------------------------------------------------------------
        # Ordering and limit
        # ---------------------------------------------------------------------

        total_rows = len(results)

        if not randomize:
            results.sort(
                key=lambda item: (
                    item["check_in"],
                    float(item.get("price_per_night", 0) or 0),
                    str(item.get("code", "")),
                )
            )

        results = results[:limit]

        # ---------------------------------------------------------------------
        # Enrich results like search_lodgings
        # ---------------------------------------------------------------------

        for item in results:

            lodging_id = item["lodging_id"]

            amenities = (
                LodgingAmenity()
                .where(
                    {
                        "amenity_id": (
                            LodgingAmenityAssignment()
                            .fields(["amenity_id"])
                            .where({"lodging_id": lodging_id})
                            .sql(remove_offset_limit=True)
                        ),
                        "op": "in",
                    }
                )
                .all(
                    collection=False,
                    conn=conn,
                )
            )

            item["amenities"] = amenities

            item.update(
                HelperLocality.get(
                    item=item,
                    conn=conn,
                )
            )

        return {
            "random": randomize,
            "limit": limit,
            "nights": nights,
            "days_ahead": days_ahead,
            "results": results,
            "total_rows": total_rows,
        }

    @tools.cors
    @cherrypy.tools.json_out()
    def get_lodgings_destinations(self, **kwargs):

        conn = Lodging().get_connection()

        sql = ("""
                SELECT DISTINCT `state_id`, `municipality_id`, `locality_id`
                FROM `{table}`
                WHERE
                    `status` = 'active'
            """).format(table=Lodging()._TABLE)

        args = []
        results = conn.execute(sql, *args, connection=None)

        for item in results:

            item.update(
                HelperLocality.get(
                    item=item,
                    conn=conn,
                )
            )

        return {
            "results": results,
            "total_rows": len(results),
        }

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    @tools.validate_body_params(
        [
            "lodging_id",
            "check_in",
            "check_out",
            "guests",
            "first_name",
            "last_name",
            "email",
            "phone",
        ]
    )
    def create_lodging_reservation(self, **kwargs):

        reservation_session_id = str(
            cherrypy.request.headers.get(
                "X-Reservation-Session-Id",
                "",
            )
            or ""
        ).strip()

        if not reservation_session_id:

            raise cherrypy.HTTPError(
                400,
                "X-Reservation-Session-Id is required",
            )

        data = cherrypy.request.json

        lodging_id = data["lodging_id"]

        check_in = data["check_in"]
        check_out = data["check_out"]

        guests = int(
            data.get(
                "guests",
                1,
            )
            or 1
        )

        conn = LodgingReservation().get_connection()

        try:

            conn.begin(conn)

            # -------------------------------------------------------------
            # Lodging
            # -------------------------------------------------------------

            lodging = (
                Lodging()
                .where(
                    {
                        "lodging_id": lodging_id,
                    }
                )
                .one_or_none(
                    conn=conn,
                )
            )

            if not lodging:

                raise cherrypy.HTTPError(
                    404,
                    "Lodging not found",
                )

            # -------------------------------------------------------------
            # Dates
            # -------------------------------------------------------------

            try:

                check_in_date = datetime.strptime(
                    check_in,
                    "%Y-%m-%d",
                ).date()

                check_out_date = datetime.strptime(
                    check_out,
                    "%Y-%m-%d",
                ).date()

            except ValueError:

                raise cherrypy.HTTPError(
                    400,
                    "Invalid date format. Expected YYYY-MM-DD",
                )

            if check_out_date <= check_in_date:

                raise cherrypy.HTTPError(
                    400,
                    "check_out must be greater than check_in",
                )

            nights = (check_out_date - check_in_date).days

            if guests < 1:

                raise cherrypy.HTTPError(
                    400,
                    "guests must be greater than zero",
                )

            if guests > int(lodging.max_occupancy or 0):

                raise cherrypy.HTTPError(
                    400,
                    "guests exceeds max occupancy",
                )

            now = datetime.utcnow()

            # -------------------------------------------------------------
            # Check confirmed reservation from any session
            # -------------------------------------------------------------

            existing = (
                LodgingReservation()
                .where(
                    {
                        "lodging_id": lodging_id,
                    },
                    {
                        "status": "confirmed",
                    },
                    {
                        "check_in": check_out,
                        "op": "lt",
                    },
                    {
                        "check_out": check_in,
                        "op": "gt",
                    },
                )
                .one_or_none(
                    conn=conn,
                )
            )

            if existing:

                raise cherrypy.HTTPError(
                    423,
                    "Lodging is no longer available for the selected dates",
                )

            # -------------------------------------------------------------
            # Check active pending reservation from OTHER session
            # -------------------------------------------------------------

            existing = (
                LodgingReservation()
                .where(
                    {
                        "lodging_id": lodging_id,
                    },
                    {
                        "status": "pending_payment",
                    },
                    {
                        "reservation_session_id": reservation_session_id,
                        "op": "neq",
                    },
                    {
                        "expires_at": now,
                        "op": "gt",
                    },
                    {
                        "check_in": check_out,
                        "op": "lt",
                    },
                    {
                        "check_out": check_in,
                        "op": "gt",
                    },
                )
                .one_or_none(
                    conn=conn,
                )
            )

            if existing:

                raise cherrypy.HTTPError(
                    423,
                    "Lodging is no longer available for the selected dates",
                )

            # -------------------------------------------------------------
            # Reuse reservation from CURRENT session
            # -------------------------------------------------------------

            session_reservation = (
                LodgingReservation()
                .where(
                    {
                        "reservation_session_id": reservation_session_id,
                    }
                )
                .one_or_none(
                    conn=conn,
                )
            )

            if session_reservation:

                #
                # Defensive validation:
                # same session must belong to same stay.
                #

                if (
                    session_reservation.lodging_id != lodging_id
                    or str(session_reservation.check_in) != check_in
                    or str(session_reservation.check_out) != check_out
                ):

                    raise cherrypy.HTTPError(
                        409,
                        "Reservation session does not match the selected stay",
                    )

                #
                # Reuse even if previous hold expired,
                # because no other active reservation
                # currently owns the dates.
                #

                session_reservation.status = "pending_payment"

                session_reservation.expires_at = now + timedelta(minutes=30)

                session_reservation.updated_at = now

                session_reservation.update(
                    conn=conn,
                )

                conn.commit(conn)

                return {
                    "reservation_id": session_reservation.reservation_id,
                    "status": session_reservation.status,
                    "expires_at": session_reservation.expires_at,
                    "reused": True,
                }

            # -------------------------------------------------------------
            # Create reservation
            # -------------------------------------------------------------

            data["code"] = Serie.generate(
                reference="general",
                key="lodging_reservation",
                prefix="RSV-",
                conn=conn,
            )

            reservation_id = str(uuid.uuid4())

            reservation = LodgingReservation()

            reservation.set_attrs(
                {
                    "reservation_id": reservation_id,
                    "reservation_session_id": reservation_session_id,
                    "lodging_id": lodging_id,
                    "code": data["code"],
                    "check_in": check_in,
                    "check_out": check_out,
                    "guests": guests,
                    "first_name": data["first_name"],
                    "last_name": data["last_name"],
                    "email": data["email"],
                    "phone": data["phone"],
                    "status": "pending_payment",
                    "expires_at": (now + timedelta(minutes=30)),
                }
            )

            reservation.insert(
                conn=conn,
            )

            # -------------------------------------------------------------
            # Lodging charge
            # -------------------------------------------------------------

            unit_price = float(lodging.price_per_night or 0)

            subtotal = unit_price * nights

            charge = LodgingReservationCharge()

            charge.set_attrs(
                {
                    "charge_id": str(uuid.uuid4()),
                    "reservation_id": reservation_id,
                    "type": "lodging",
                    "name": "Hospedaje",
                    "description": "%s noche(s)" % nights,
                    "quantity": nights,
                    "unit_price": unit_price,
                    "subtotal": subtotal,
                    "taxes": 0,
                    "total": subtotal,
                    "currency": lodging.currency,
                }
            )

            charge.insert(
                conn=conn,
            )

            # -------------------------------------------------------------
            # Commit
            # -------------------------------------------------------------

            conn.commit(conn)

            return {
                "reservation_id": reservation_id,
                "status": "pending_payment",
                "expires_at": reservation.expires_at,
                "reused": False,
                "nights": nights,
                "charges": [
                    charge.as_dict(),
                ],
                "total": subtotal,
            }

        except pymysql.err.IntegrityError as error:

            conn.rollback(conn)

            raise cherrypy.HTTPError(
                409,
                str(error),
            )

        except cherrypy.HTTPError as error:

            conn.rollback(conn)

            raise error

        except Exception as error:

            conn.rollback(conn)

            raise cherrypy.HTTPError(
                500,
                str(error),
            )

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_lodging_reservations(self, **kwargs):

        result = {
            "results": [],
            "total_rows": 0,
        }

        offset = int(
            kwargs.get(
                "offset",
                0,
            )
        )

        limit = int(
            kwargs.get(
                "limit",
                50,
            )
        )

        look_for = str(
            kwargs.get(
                "look_for",
                "",
            )
            or ""
        ).strip()

        start_date = str(
            kwargs.get(
                "start_date",
                "",
            )
            or ""
        ).strip()

        end_date = str(
            kwargs.get(
                "end_date",
                "",
            )
            or ""
        ).strip()

        filters = kwargs.get(
            "filters",
            "[]",
        )

        criterias = []

        # ---------------------------------------------------------------------
        # Search
        # ---------------------------------------------------------------------

        if look_for:

            criterias.append(
                _OR(
                    {
                        "code": look_for,
                        "op": "like",
                    },
                    {
                        "first_name": look_for,
                        "op": "like",
                    },
                    {
                        "last_name": look_for,
                        "op": "like",
                    },
                    {
                        "email": look_for,
                        "op": "like",
                    },
                    {
                        "phone": look_for,
                        "op": "like",
                    },
                )
            )

        # ---------------------------------------------------------------------
        # Stay date range
        #
        # Reservation overlaps requested range:
        #
        # reservation.check_in < end_date
        # reservation.check_out > start_date
        # ---------------------------------------------------------------------

        if start_date and end_date:

            criterias += [
                {
                    "check_in": end_date,
                    "op": "lt",
                },
                {
                    "check_out": start_date,
                    "op": "gt",
                },
            ]

        elif start_date:

            criterias.append(
                {
                    "check_out": start_date,
                    "op": "gte",
                }
            )

        elif end_date:

            criterias.append(
                {
                    "check_in": end_date,
                    "op": "lte",
                }
            )

        # ---------------------------------------------------------------------
        # Filters
        # ---------------------------------------------------------------------

        criterias += Utils().convert_filters(
            filters,
            force_status=False,
        )

        # ---------------------------------------------------------------------
        # Query
        # ---------------------------------------------------------------------

        query = Query(model=LodgingReservation())

        query.where(*criterias)

        query.limit(limit)

        query.offset(offset)

        query.order_by(
            [
                "-created_at",
            ]
        )

        conn = LodgingReservation().get_connection()

        reservations = query.all(
            collection=False,
            conn=conn,
        )

        result["total_rows"] = query.count(conn=conn)

        # ---------------------------------------------------------------------
        # Additional information
        # ---------------------------------------------------------------------

        for reservation in reservations:

            lodging = Lodging().where({"lodging_id": reservation["lodging_id"]}).one_or_none(conn=conn)

            reservation["lodging"] = lodging.as_dict() if lodging else None

            charges = (
                LodgingReservationCharge()
                .where({"reservation_id": reservation["reservation_id"]})
                .all(
                    collection=False,
                    conn=conn,
                    ignore_limit=True,
                )
            )

            reservation["total"] = sum(
                float(
                    charge.get(
                        "total",
                        0,
                    )
                    or 0
                )
                for charge in charges
            )

            reservation["guest_name"] = (
                "{} {}".format(
                    reservation.get(
                        "first_name",
                        "",
                    ),
                    reservation.get(
                        "last_name",
                        "",
                    ),
                )
            ).strip()

            reservation["lodging_name"] = lodging.name if lodging else ""

        result["results"] = reservations

        if not reservations:

            cherrypy.response.status = "204 No Content"

            return {}

        return result

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_lodging_reservation(self, reservation_id, **kwargs):

        conn = LodgingReservation().get_connection()

        reservation = LodgingReservation().where({"reservation_id": reservation_id}).one_or_none(conn=conn)

        if reservation is None:

            raise cherrypy.HTTPError(404, "Reservation not found")

        charges = LodgingReservationCharge().where({"reservation_id": reservation_id}).all(collection=False, conn=conn)

        response = reservation.as_dict()

        response["lodging"] = Lodging().where({"lodging_id": reservation.lodging_id}).one_or_none(conn=conn).as_dict()
        response["charges"] = charges

        return response

    # -------------------------------------------------------------------------
    # CREATE RESERVATION PAYMENT
    # -------------------------------------------------------------------------

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    @tools.validate_body_params(
        [
            "provider",
        ]
    )
    def create_lodging_reservation_payment(self, reservation_id, **kwargs):

        body = cherrypy.request.json

        provider = body.get("provider", "")

        if provider not in [
            "paypal",
            "mercado_pago",
            "transfer",
            "courtesy",
        ]:
            raise cherrypy.HTTPError(
                400,
                "Invalid payment provider",
            )

        conn = LodgingReservation().get_connection()
        try:

            #
            # Reservation
            #

            reservation = (
                LodgingReservation()
                .where(
                    {
                        "reservation_id": reservation_id,
                    }
                )
                .one_or_none(
                    conn=conn,
                )
            )

            if not reservation:

                raise cherrypy.HTTPError(
                    404,
                    "Reservation not found",
                )

            #
            # Only pending reservations can
            # create new payment attempts.
            #

            if reservation.status != "pending_payment":

                raise cherrypy.HTTPError(
                    409,
                    "Reservation is not pending payment",
                )

            #
            # Validate expiration.
            #

            now = datetime.utcnow()

            if reservation.expires_at and reservation.expires_at <= now:

                raise cherrypy.HTTPError(
                    409,
                    "Reservation has expired",
                )

            #
            # Check if reservation was already paid.
            #

            paid_payment = (
                LodgingReservationPayment()
                .where(
                    {
                        "reservation_id": reservation_id,
                    },
                    {
                        "status": "paid",
                    },
                )
                .one_or_none(
                    conn=conn,
                )
            )

            if paid_payment:

                raise cherrypy.HTTPError(
                    409,
                    "Reservation is already paid",
                )

            #
            # Calculate amount from persisted charges.
            #
            # Never trust an amount coming from
            # the browser.
            #

            charges = (
                LodgingReservationCharge()
                .where(
                    {
                        "reservation_id": reservation_id,
                    }
                )
                .all(
                    collection=False,
                    conn=conn,
                    ignore_limit=True,
                )
            )

            amount = sum(float(charge.get("total", 0) or 0) for charge in charges)

            if amount <= 0:

                raise cherrypy.HTTPError(
                    409,
                    "Reservation has no payable charges",
                )

            if provider == "transfer":

                existing_payment = (
                    LodgingReservationPayment()
                    .where(
                        {"reservation_id": reservation_id},
                        {"provider": "transfer"},
                        {"status": "pending"},
                    )
                    .one_or_none(conn=conn)
                )

                if existing_payment:
                    return existing_payment.as_dict()

            #
            # Create payment attempt.
            #

            payment = LodgingReservationPayment()

            payment.payment_id = str(uuid.uuid4())
            payment.reservation_id = reservation_id
            payment.provider = provider
            payment.provider_reference = ""
            payment.provider_payment_id = ""
            payment.amount = amount
            payment.currency = reservation.currency
            payment.status = "pending"
            payment.created_at = datetime.utcnow()
            payment.updated_at = datetime.utcnow()

            payment.insert(
                conn=conn,
            )
            return payment.as_dict()

        except pymysql.err.IntegrityError as error:

            conn.rollback(conn)

            raise cherrypy.HTTPError(409, str(error))

        except cherrypy.HTTPError as error:

            conn.rollback(conn)

            raise error

        except Exception as error:

            conn.rollback(conn)

            raise cherrypy.HTTPError(500, str(error))

        finally:
            pass

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    @tools.validate_body_params(
        [
            "status",
        ]
    )
    def patch_lodging_reservation(self, reservation_id, **kwargs):

        body = cherrypy.request.json

        allowed = [
            "status",
        ]

        for key in list(body.keys()):
            if key not in allowed:
                body.pop(key)

        conn = LodgingReservation().get_connection()

        reservation = (
            LodgingReservation()
            .where(
                {
                    "reservation_id": reservation_id,
                }
            )
            .one_or_none(
                conn=conn,
            )
        )

        if not reservation:

            raise cherrypy.HTTPError(
                404,
                "Reservation not found",
            )

        reservation.set_attrs(body)
        reservation.updated_at = datetime.utcnow()

        reservation.update(conn=conn)

        return reservation.as_dict()

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    @tools.validate_body_params(
        [
            "lodging_id",
            "check_in",
            "check_out",
            "adults",
            "children",
            "first_name",
            "last_name",
            "payment_type",
        ]
    )
    def create_manual_lodging_reservation(self, **kwargs):

        data = cherrypy.request.json

        lodging_id = data.get("lodging_id")

        payment_type = data.get(
            "payment_type",
            "",
        )

        if payment_type not in [
            "transfer",
            "courtesy",
        ]:

            raise cherrypy.HTTPError(
                400,
                "Invalid payment type",
            )

        try:

            check_in = datetime.strptime(
                data.get("check_in"),
                "%Y-%m-%d",
            )

            check_out = datetime.strptime(
                data.get("check_out"),
                "%Y-%m-%d",
            )

        except Exception:

            raise cherrypy.HTTPError(
                400,
                "Invalid reservation dates",
            )

        if check_out <= check_in:

            raise cherrypy.HTTPError(
                400,
                "check_out must be after check_in",
            )

        adults = int(
            data.get(
                "adults",
                0,
            )
            or 0
        )

        children = int(
            data.get(
                "children",
                0,
            )
            or 0
        )

        guests = adults + children

        if adults < 1:

            raise cherrypy.HTTPError(
                400,
                "At least one adult is required",
            )

        nights = (check_out - check_in).days

        conn = LodgingReservation().get_connection()

        try:

            # -------------------------------------------------------------
            # Lodging
            # -------------------------------------------------------------

            lodging = (
                Lodging()
                .where(
                    {
                        "lodging_id": lodging_id,
                    },
                    {
                        "status": "active",
                    },
                )
                .one_or_none(
                    conn=conn,
                )
            )

            if not lodging:

                raise cherrypy.HTTPError(
                    404,
                    "Lodging not found",
                )

            if guests > int(lodging.max_occupancy or 0):

                raise cherrypy.HTTPError(
                    400,
                    "guests exceeds max occupancy",
                )

            # -------------------------------------------------------------
            # Availability
            #
            # We MUST check again here.
            # The availability search in the modal is not enough because
            # another reservation may have been created afterwards.
            # -------------------------------------------------------------

            existing = (
                LodgingReservation()
                .where(
                    {
                        "lodging_id": lodging_id,
                    },
                    {
                        "status": "confirmed",
                    },
                    {
                        "check_in": check_out,
                        "op": "lt",
                    },
                    {
                        "check_out": check_in,
                        "op": "gt",
                    },
                )
                .one_or_none(
                    conn=conn,
                )
            )

            if existing is None:

                existing = (
                    LodgingReservation()
                    .where(
                        {
                            "lodging_id": lodging_id,
                        },
                        {
                            "status": "pending_payment",
                        },
                        {
                            "expires_at": datetime.utcnow(),
                            "op": "gt",
                        },
                        {
                            "check_in": check_out,
                            "op": "lt",
                        },
                        {
                            "check_out": check_in,
                            "op": "gt",
                        },
                    )
                    .one_or_none(
                        conn=conn,
                    )
                )

            if existing:

                raise cherrypy.HTTPError(
                    409,
                    "Lodging is not available for the selected dates",
                )

            # -------------------------------------------------------------
            # Reservation
            # -------------------------------------------------------------

            code = Serie.generate(
                reference="general",
                key="lodging_reservation",
                prefix="RSV-",
                conn=conn,
            )

            reservation_id = str(uuid.uuid4())

            reservation = LodgingReservation()

            reservation.set_attrs(
                {
                    "reservation_id": reservation_id,
                    "lodging_id": lodging_id,
                    "code": code,
                    "check_in": check_in,
                    "check_out": check_out,
                    "adults": adults,
                    "children": children,
                    "guests": guests,
                    "nights": nights,
                    "first_name": data.get(
                        "first_name",
                        "",
                    ),
                    "last_name": data.get(
                        "last_name",
                        "",
                    ),
                    "email": data.get(
                        "email",
                        "",
                    ),
                    "phone": data.get(
                        "phone",
                        "",
                    ),
                    "currency": lodging.currency,
                    "observations": data.get(
                        "observations",
                        "",
                    ),
                    "status": "confirmed",
                    "expires_at": None,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                },
                ignore_restricted=True,
            )

            reservation.insert(
                conn=conn,
            )

            # -------------------------------------------------------------
            # Charge
            # -------------------------------------------------------------

            unit_price = float(lodging.price_per_night or 0)

            if payment_type == "courtesy":

                unit_price = 0

            subtotal = unit_price * nights

            charge = LodgingReservationCharge()

            charge.set_attrs(
                {
                    "charge_id": str(uuid.uuid4()),
                    "reservation_id": reservation_id,
                    "type": "lodging",
                    "name": ("Hospedaje / Cortesía" if payment_type == "courtesy" else "Hospedaje"),
                    "description": "%s noche(s)" % nights,
                    "quantity": nights,
                    "unit_price": unit_price,
                    "subtotal": subtotal,
                    "taxes": 0,
                    "total": subtotal,
                    "currency": lodging.currency,
                    "status": "active",
                },
                ignore_restricted=True,
            )

            charge.insert(
                conn=conn,
            )

            # -------------------------------------------------------------
            # Payment
            # -------------------------------------------------------------

            payment = LodgingReservationPayment()

            payment.set_attrs(
                {
                    "payment_id": str(uuid.uuid4()),
                    "reservation_id": reservation_id,
                    "provider": payment_type,
                    "provider_reference": "",
                    "provider_payment_id": "",
                    "amount": subtotal,
                    "currency": lodging.currency,
                    "status": "paid",
                },
                ignore_restricted=True,
            )

            payment.insert(
                conn=conn,
            )

            # -------------------------------------------------------------
            # Commit
            # -------------------------------------------------------------

            conn.commit(conn)

            return {
                "reservation_id": reservation_id,
                "code": code,
                "status": "confirmed",
                "payment_type": payment_type,
                "nights": nights,
                "total": subtotal,
                "charge": charge.as_dict(),
                "payment": payment.as_dict(),
            }

        except pymysql.err.IntegrityError as error:

            conn.rollback(conn)

            raise cherrypy.HTTPError(
                409,
                str(error),
            )

        except cherrypy.HTTPError as error:

            conn.rollback(conn)

            raise error

        except Exception as error:

            conn.rollback(conn)

            raise cherrypy.HTTPError(
                500,
                str(error),
            )

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_lodging_reservation_payments(self, reservation_id, **kwargs):

        result = {
            "results": [],
            "total_rows": 0,
        }

        conn = LodgingReservation().get_connection()
        reservation = (
            LodgingReservation()
            .where(
                {
                    "reservation_id": reservation_id,
                }
            )
            .one_or_none(
                conn=conn,
            )
        )

        if not reservation:

            raise cherrypy.HTTPError(
                404,
                "Reservation not found",
            )

        payments = (
            LodgingReservationPayment()
            .where(
                {
                    "reservation_id": reservation_id,
                }
            )
            .all(
                collection=False,
                conn=conn,
                ignore_limit=True,
            )
        )

        result["results"] = payments
        result["total_rows"] = len(payments)
        return result

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_lodging_reservation_payment(self, reservation_id, payment_id, **kwargs):

        conn = LodgingReservationPayment().get_connection()

        payment = (
            LodgingReservationPayment()
            .where(
                {
                    "reservation_id": reservation_id,
                    "payment_id": payment_id,
                }
            )
            .one_or_none(
                conn=conn,
            )
        )

        if not payment:

            raise cherrypy.HTTPError(
                404,
                "Payment not found",
            )

        return payment.as_dict()

    # @tools.cors
    # @cherrypy.tools.json_out()
    # @cherrypy.tools.json_in()
    # @tools.secured()
    # def patch_lodging_reservation_payment(self, reservation_id, payment_id, **kwargs):
    #     allowed = [
    #         "provider_reference",
    #         "provider_payment_id",
    #         "status",
    #     ]

    #     body = cherrypy.request.json

    #     conn = LodgingReservationPayment().get_connection()

    #     payment = (
    #         LodgingReservationPayment()
    #         .where(
    #             {
    #                 "reservation_id": reservation_id,
    #                 "payment_id": payment_id,
    #             }
    #         )
    #         .one_or_none(
    #             conn=conn,
    #         )
    #     )

    #     if not payment:

    #         raise cherrypy.HTTPError(
    #             404,
    #             "Payment not found",
    #         )

    #     for key in list(body.keys()):
    #         if key not in allowed:
    #             body.pop(key)

    #     payment.set_attrs(body)
    #     payment.updated_at = datetime.utcnow()

    #     payment.update(conn=conn)

    #     return payment.as_dict()

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    def patch_lodging_reservation_payment(self, reservation_id, payment_id, **kwargs):
        allowed = [
            "provider_reference",
            "provider_payment_id",
            "status",
        ]

        body = cherrypy.request.json

        conn = LodgingReservationPayment().get_connection()

        payment = (
            LodgingReservationPayment()
            .where(
                {
                    "reservation_id": reservation_id,
                    "payment_id": payment_id,
                }
            )
            .one_or_none(
                conn=conn,
            )
        )

        if not payment:

            raise cherrypy.HTTPError(
                404,
                "Payment not found",
            )

        if payment.provider == "transfer" and "status" in body:
            raise cherrypy.HTTPError(
                403,
                "Transfer payment status requires manager approval",
            )

        previous_status = payment.status

        for key in list(body.keys()):

            if key not in allowed:

                body.pop(key)

        payment.set_attrs(body)

        payment.updated_at = datetime.utcnow()

        payment.update(
            conn=conn,
        )

        #
        # Reservation confirmation notification
        #
        # Only send when the payment changes
        # from a non-paid state to paid.
        #

        became_paid = previous_status != "paid" and payment.status == "paid"

        if became_paid:

            try:

                reservation = self.get_lodging_reservation(reservation_id)
                charges = reservation.pop("charges", [])
                lodging = reservation.pop("lodging", {})

                total = sum(
                    float(
                        charge.get(
                            "total",
                            0,
                        )
                        or 0
                    )
                    for charge in charges
                )

                notification_data = {
                    "reservation": reservation,
                    "lodging": lodging,
                    "payment": payment.as_dict(),
                    "charges": charges,
                    "total": total,
                }

                notification = Notification()

                notification.send_lodging_reservation_confirmation(notification_data)

                notification.send_lodging_reservation_notification(
                    {
                        **notification_data,
                        "to": [
                            "juancarlos.valenzuela@wesmexico.com",
                        ],
                        "cc": [
                            "olafcazarez@gmail.com",
                        ],
                    }
                )

            except Exception as error:

                #
                # Important:
                #
                # Payment was already confirmed.
                # An email failure must NOT turn
                # the payment request into a failure.
                #

                print(
                    "Lodging reservation confirmation " "email failed:",
                    error,
                )

        return payment.as_dict()

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    @tools.validate_body_params(
        [
            "asset_id",
            "url",
        ]
    )
    def create_lodging_reservation_payment_receipt(self, reservation_id, payment_id, **kwargs):

        body = cherrypy.request.json

        asset_id = str(body.get("asset_id") or "").strip()

        url = str(body.get("url") or "").strip()

        if not asset_id or not url:
            raise cherrypy.HTTPError(
                400,
                "Invalid receipt data",
            )

        conn = LodgingReservationPayment().get_connection()

        try:

            # -------------------------------------------------
            # Reservation
            # -------------------------------------------------

            reservation = (
                LodgingReservation()
                .where(
                    {
                        "reservation_id": reservation_id,
                    }
                )
                .one_or_none(conn=conn)
            )

            if not reservation:
                raise cherrypy.HTTPError(
                    404,
                    "Reservation not found",
                )

            if reservation.status != "pending_payment":
                raise cherrypy.HTTPError(
                    409,
                    "Reservation is not pending payment",
                )

            # -------------------------------------------------
            # Payment
            # -------------------------------------------------

            payment = (
                LodgingReservationPayment()
                .where(
                    {
                        "reservation_id": reservation_id,
                        "payment_id": payment_id,
                    }
                )
                .one_or_none(conn=conn)
            )

            if not payment:
                raise cherrypy.HTTPError(
                    404,
                    "Payment not found",
                )

            if payment.provider != "transfer":
                raise cherrypy.HTTPError(
                    400,
                    "Payment provider must be transfer",
                )

            if payment.status != "pending":
                raise cherrypy.HTTPError(
                    409,
                    "Payment is not pending",
                )

            # -------------------------------------------------
            # Validate uploaded asset
            # -------------------------------------------------

            # asset = (
            #     Asset()
            #     .where(
            #         {
            #             "asset_id": asset_id,
            #         }
            #     )
            #     .one_or_none(conn=conn)
            # )

            # if not asset:
            #     raise cherrypy.HTTPError(
            #         404,
            #         "Receipt asset not found",
            #     )

            # expected_url = "resources/assets/{}".format(asset.name)

            # if url != expected_url:
            #     raise cherrypy.HTTPError(
            #         400,
            #         "Receipt URL does not match asset",
            #     )

            # if asset.type not in [
            #     "application/pdf",
            #     "image/jpeg",
            #     "image/png",
            # ]:
            #     raise cherrypy.HTTPError(
            #         400,
            #         "Invalid receipt file type",
            #     )

            # if int(asset.size or 0) > 5 * 1024 * 1024:
            #     raise cherrypy.HTTPError(
            #         400,
            #         "Receipt exceeds 5 MB",
            #     )

            # -------------------------------------------------
            # Prevent duplicate pending reviews
            # -------------------------------------------------

            existing_review = (
                LodgingReservationPaymentReview()
                .where(
                    {
                        "payment_id": payment_id,
                        "status": "pending",
                    }
                )
                .one_or_none(conn=conn)
            )

            if existing_review:
                raise cherrypy.HTTPError(
                    409,
                    "Payment already has a pending review",
                )

            # -------------------------------------------------
            # Create review
            # -------------------------------------------------

            now = datetime.utcnow()

            review = LodgingReservationPaymentReview()

            review.review_id = str(uuid.uuid4())
            review.payment_id = payment_id
            review.asset_id = asset_id
            review.url = url
            review.status = "pending"
            review.created_at = now
            review.updated_at = now

            review.insert(conn=conn)

            # -------------------------------------------------
            # Update payment
            # -------------------------------------------------

            payment.status = "pending_verification"
            payment.updated_at = now

            payment.update(conn=conn)

            # -------------------------------------------------
            # Hold reservation for manager review
            # -------------------------------------------------

            reservation.expires_at = now + timedelta(hours=24)

            reservation.updated_at = now
            reservation.update(conn=conn)

            # -------------------------------------------------
            # Commit
            # -------------------------------------------------

            conn.commit(conn)

            try:

                reservation_data = self.get_lodging_reservation(reservation_id)

                lodging = reservation_data.pop("lodging", {})
                reservation_data.pop("charges", None)

                erp_admin_url = ("https://erp.wesmexico.com" "/#/lodging/reservation/payment-review/{}").format(
                    review.review_id
                )

                receipt_url = "https://erp.wesmexico.com/" + review.url.lstrip("/")

                Notification().send_lodging_transfer_review_notification(
                    {
                        "reservation": reservation_data,
                        "lodging": lodging,
                        "payment": payment.as_dict(),
                        "review": review.as_dict(),
                        "receipt_url": receipt_url,
                        "review_url": erp_admin_url,
                        "to": [
                            "olafcazarez@gmail.com",
                            "juancarlos.valenzuela@wesmexico.com",
                        ],
                    }
                )

            except Exception as error:
                print(error)
                logging.exception("Lodging transfer review notification failed")

            return {
                "review": review.as_dict(),
                "payment": payment.as_dict(),
                "reservation_id": reservation_id,
                "message": "Receipt submitted for verification",
            }

        except cherrypy.HTTPError:
            conn.rollback(conn)
            raise

        except pymysql.err.IntegrityError as error:
            conn.rollback(conn)
            raise cherrypy.HTTPError(
                409,
                str(error),
            )

        except Exception:
            conn.rollback(conn)
            raise

    @tools.cors
    @cherrypy.tools.json_out()
    @tools.secured()
    def get_lodging_reservation_payment_review(self, review_id, **kwargs):

        conn = LodgingReservationPaymentReview().get_connection()

        review = (
            LodgingReservationPaymentReview()
            .where(
                {
                    "review_id": review_id,
                }
            )
            .one_or_none(conn=conn)
        )

        if not review:
            raise cherrypy.HTTPError(
                404,
                "Payment review not found",
            )

        payment = (
            LodgingReservationPayment()
            .where(
                {
                    "payment_id": review.payment_id,
                }
            )
            .one_or_none(conn=conn)
        )

        if not payment:
            raise cherrypy.HTTPError(
                404,
                "Payment not found",
            )

        reservation = self.get_lodging_reservation(payment.reservation_id)

        return {
            "review": review.as_dict(),
            "payment": payment.as_dict(),
            "reservation": reservation,
        }

    @tools.cors
    @cherrypy.tools.json_out()
    @cherrypy.tools.json_in()
    @tools.secured()
    @tools.validate_body_params(["decision"])
    def decide_lodging_reservation_payment_review(self, review_id, **kwargs):

        decision = cherrypy.request.json.get("decision")

        if decision not in ["approved", "rejected"]:
            raise cherrypy.HTTPError(
                400,
                "Invalid review decision",
            )

        conn = LodgingReservationPaymentReview().get_connection()

        send_confirmation = False
        reservation_id = None
        payment_data = None

        try:

            # Serialize decisions on this review.
            # Assumes conn is a transaction-capable DB connection
            # with the same commit/rollback API used elsewhere.
            # with conn.get_connection().cursor() as cursor:
            #     cursor.execute(
            #         """
            #         SELECT payment_id
            #         FROM lodgings_reservations_payments_reviews
            #         WHERE review_id = %s
            #         FOR UPDATE
            #         """,
            #         (review_id,),
            #     )
            #     locked_review = cursor.fetchone()

            # if not locked_review:
            #     raise cherrypy.HTTPError(
            #         404,
            #         "Payment review not found",
            #     )

            review = LodgingReservationPaymentReview().where({"review_id": review_id}).one_or_none(conn=conn)

            if review.status != "pending":
                raise cherrypy.HTTPError(
                    409,
                    "Review has already been processed",
                )

            payment = LodgingReservationPayment().where({"payment_id": review.payment_id}).one_or_none(conn=conn)

            if not payment:
                raise cherrypy.HTTPError(
                    404,
                    "Payment not found",
                )

            reservation_id = payment.reservation_id

            # # Lock reservation before changing its state.
            # with conn.get_connection().cursor() as cursor:
            #     cursor.execute(
            #         """
            #         SELECT reservation_id
            #         FROM lodgings_reservations
            #         WHERE reservation_id = %s
            #         FOR UPDATE
            #         """,
            #         (reservation_id,),
            #     )

            #     if not cursor.fetchone():
            #         raise cherrypy.HTTPError(
            #             404,
            #             "Reservation not found",
            #         )

            reservation = LodgingReservation().where({"reservation_id": reservation_id}).one_or_none(conn=conn)

            if payment.provider != "transfer":
                raise cherrypy.HTTPError(
                    409,
                    "Payment is not a bank transfer",
                )

            if payment.status != "pending_verification":
                raise cherrypy.HTTPError(
                    409,
                    "Payment is not awaiting verification",
                )

            if reservation.status != "pending_payment":
                raise cherrypy.HTTPError(
                    409,
                    "Reservation is not pending payment",
                )

            now = datetime.utcnow()

            if reservation.expires_at and reservation.expires_at <= now:
                raise cherrypy.HTTPError(
                    409,
                    "Reservation review period has expired",
                )

            # Prevent approving another payment on the
            # same reservation.
            paid_payment = (
                LodgingReservationPayment()
                .where(
                    {"reservation_id": reservation_id},
                    {"status": "paid"},
                )
                .one_or_none(conn=conn)
            )

            if paid_payment:
                raise cherrypy.HTTPError(
                    409,
                    "Reservation already has a paid payment",
                )

            review.status = decision
            review.reviewed_at = now
            review.updated_at = now

            # Populate reviewed_by from your authenticated
            # ERP session's user ID.
            # review.reviewed_by = current_user_id

            if decision == "approved":

                payment.status = "paid"
                reservation.status = "confirmed"
                reservation.expires_at = None

                send_confirmation = True

            else:

                payment.status = "failed"
                reservation.status = "cancelled"

                # Keep the reservation pending until its
                # review hold expires, allowing a new
                # payment attempt if business rules permit.

            payment.updated_at = now
            reservation.updated_at = now

            review.update(conn=conn)
            payment.update(conn=conn)
            reservation.update(conn=conn)

            conn.commit(conn)

            payment_data = payment.as_dict()

        except cherrypy.HTTPError:
            conn.rollback(conn)
            raise

        except Exception:
            conn.rollback(conn)
            raise

        # -------------------------------------------------
        # Customer notification (after commit)
        # -------------------------------------------------

        if send_confirmation:

            try:

                reservation_data = self.get_lodging_reservation(reservation_id)

                charges = reservation_data.pop("charges", [])
                lodging = reservation_data.pop("lodging", {})

                total = sum(float(charge.get("total", 0) or 0) for charge in charges)

                Notification().send_lodging_reservation_confirmation(
                    {
                        "reservation": reservation_data,
                        "lodging": lodging,
                        "payment": payment_data,
                        "charges": charges,
                        "total": total,
                    }
                )

            except Exception:
                logging.exception("Lodging transfer confirmation email failed")

        return {
            "review_id": review_id,
            "decision": decision,
            "payment": payment_data,
            "reservation_id": reservation_id,
            "reservation_status": ("confirmed" if decision == "approved" else "pending_payment"),
        }
