import logging
from datetime import datetime, timedelta
from typing import Any, Dict

logger = logging.getLogger(__name__)

JOURS_SEMAINE = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]


def run_simulation(
    hotel_data_full: Dict[str, Any],
    hotel_config: Dict[str, Any],
    room_name: str,
    plan_name: str,
    start: str,
    end: str,
    partner_name: str | None,
    apply_commission: bool,
    apply_partner_discount: bool,
    promo_discount: float,
) -> Dict[str, Any]:
    hotel_data = hotel_data_full.get("rooms", {})
    room_data = hotel_data.get(room_name)

    if not room_data:
        return {"error": f"Chambre '{room_name}' introuvable.", "status": 404}

    plan_key = plan_name
    plan_data = room_data.get("plans", {}).get(plan_key)
    partner_info = hotel_config.get("partners", {}).get(partner_name, {})

    if not plan_data and partner_info and partner_name:
        partner_codes = partner_info.get("codes", [])
        for p_name, p_data in room_data.get("plans", {}).items():
            if any(code.lower() in p_name.lower() for code in partner_codes):
                plan_key, plan_data = p_name, p_data
                logger.info(f"Plan trouvé via partenaire: {p_name}")
                break

    if not plan_data:
        available_plans = list(room_data.get("plans", {}).keys())
        return {
            "error": f"Plan tarifaire '{plan_name}' introuvable. Plans disponibles: {available_plans[:10]}",
            "status": 404,
        }

    dstart = datetime.strptime(start, '%Y-%m-%d').date()
    dend = datetime.strptime(end, '%Y-%m-%d').date()

    commission_rate = partner_info.get("commission", 0) / 100.0 if apply_commission else 0.0
    discount_info = partner_info.get("defaultDiscount", {})
    partner_discount_rate = discount_info.get("percentage", 0) / 100.0 if apply_partner_discount else 0.0
    promo_discount_rate = promo_discount / 100.0

    if apply_partner_discount and discount_info.get("excludePlansContaining"):
        exclude_keywords = discount_info.get("excludePlansContaining", [])
        if any(kw.lower() in plan_key.lower() for kw in exclude_keywords):
            apply_partner_discount = False
            partner_discount_rate = 0.0
            logger.info(f"Remise partenaire exclue pour le plan: {plan_key}")

    results = []
    current_date = dstart

    while current_date < dend:
        date_key = current_date.strftime("%Y-%m-%d")
        gross_price = plan_data.get(date_key)
        stock = room_data.get("stock", {}).get(date_key, 0)

        price_after_partner_discount = gross_price
        if gross_price is not None and apply_partner_discount and partner_discount_rate > 0:
            price_after_partner_discount = gross_price * (1 - partner_discount_rate)

        price_after_promo = price_after_partner_discount
        if gross_price is not None and promo_discount_rate > 0:
            price_after_promo = price_after_partner_discount * (1 - promo_discount_rate)

        commission = price_after_promo * commission_rate if price_after_promo is not None else 0
        net_price = price_after_promo - commission if price_after_promo is not None else None

        availability = "Disponible" if stock > 0 else "Complet"
        date_display = f"{JOURS_SEMAINE[current_date.weekday()]} {current_date.strftime('%d/%m')}"

        results.append({
            "date": date_key,
            "date_display": date_display,
            "stock": stock,
            "gross_price": gross_price,
            "price_after_partner_discount": price_after_partner_discount,
            "price_after_promo": price_after_promo,
            "commission": commission,
            "net_price": net_price,
            "availability": availability,
        })
        current_date += timedelta(days=1)

    valid_results = [r for r in results if r.get("gross_price") is not None]
    subtotal_brut = sum(r.get("gross_price") or 0 for r in valid_results)
    total_partner_discount = sum(
        (r.get("gross_price") or 0) - (r.get("price_after_partner_discount") or 0)
        for r in valid_results
    )
    total_promo_discount = sum(
        (r.get("price_after_partner_discount") or 0) - (r.get("price_after_promo") or 0)
        for r in valid_results
    )
    total_discount = total_partner_discount + total_promo_discount
    total_commission = sum(r.get("commission") or 0 for r in valid_results)
    total_net = subtotal_brut - total_discount - total_commission

    return {
        "simulation_info": {
            "room": room_name,
            "plan": plan_key,
            "partner": partner_name,
            "partner_commission": commission_rate * 100,
            "partner_discount": partner_discount_rate * 100,
            "promo_discount": promo_discount,
            "apply_partner_discount": apply_partner_discount,
            "start_date": start,
            "end_date": end,
            "nights": len(results),
            "source": hotel_data_full.get("report_generated_at", "Source inconnue"),
        },
        "results": results,
        "summary": {
            "subtotal_brut": subtotal_brut,
            "total_partner_discount": total_partner_discount,
            "total_promo_discount": total_promo_discount,
            "total_discount": total_discount,
            "total_commission": total_commission,
            "total_net": total_net,
        },
    }
