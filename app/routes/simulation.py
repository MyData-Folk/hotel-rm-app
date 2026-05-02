import logging
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Request

from app.middleware import limiter
from app.schemas import AvailabilityRequest, SimulateIn
from app.services.hotel_service import load_hotel_config, load_hotel_data
from app.services.simulator import run_simulation
from app.utils import decode_hotel_id

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Simulation"])

JOURS_SEMAINE = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]


@router.post("/simulate")
@limiter.limit("60/minute")
async def simulate(request: Request, body: SimulateIn):
    try:
        hotel_id = decode_hotel_id(body.hotel_id)
        logger.info(f"Simulation demandée pour {hotel_id}, chambre: {body.room}, plan: {body.plan}")

        dstart = datetime.strptime(body.start, '%Y-%m-%d').date()
        dend = datetime.strptime(body.end, '%Y-%m-%d').date()

        if dstart >= dend:
            raise HTTPException(status_code=400, detail="La date de début doit être avant la date de fin")

        hotel_data_full = load_hotel_data(hotel_id)
        hotel_config = load_hotel_config(hotel_id)

        result = run_simulation(
            hotel_data_full=hotel_data_full,
            hotel_config=hotel_config,
            room_name=body.room,
            plan_name=body.plan,
            start=body.start,
            end=body.end,
            partner_name=body.partner_name,
            apply_commission=body.apply_commission,
            apply_partner_discount=body.apply_partner_discount,
            promo_discount=body.promo_discount,
        )

        if "error" in result:
            raise HTTPException(status_code=result["status"], detail=result["error"])

        logger.info(f"Simulation terminée pour {hotel_id}: {result['simulation_info']['nights']} jours")
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur simulation: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Erreur lors de la simulation")


@router.post("/availability", tags=["Availability"])
@limiter.limit("60/minute")
async def get_availability(request: Request, body: AvailabilityRequest):
    try:
        hotel_id = decode_hotel_id(body.hotel_id)

        start_date = datetime.strptime(body.start_date, '%Y-%m-%d').date()
        end_date = datetime.strptime(body.end_date, '%Y-%m-%d').date()

        if start_date >= end_date:
            raise HTTPException(status_code=400, detail="La date de début doit être avant la date de fin")

        hotel_data_full = load_hotel_data(hotel_id)
        hotel_data = hotel_data_full.get("rooms", {})

        room_types = body.room_types if body.room_types else list(hotel_data.keys())

        dates_in_period = []
        current_date = start_date
        while current_date < end_date:
            dates_in_period.append(current_date.strftime("%Y-%m-%d"))
            current_date += timedelta(days=1)

        availability_data = {}
        for room_name in room_types:
            if room_name in hotel_data:
                room_info = hotel_data[room_name]
                availability_data[room_name] = {}
                for date_str in dates_in_period:
                    availability_data[room_name][date_str] = room_info.get("stock", {}).get(date_str, 0)

        date_display = {}
        for date_str in dates_in_period:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            date_display[date_str] = f"{JOURS_SEMAINE[date_obj.weekday()]} {date_obj.strftime('%d/%m')}"

        return {
            "hotel_id": hotel_id,
            "period": {
                "start_date": body.start_date,
                "end_date": body.end_date,
                "dates": dates_in_period,
                "date_display": date_display,
            },
            "availability": availability_data,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur disponibilités: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur lors du calcul des disponibilités")
