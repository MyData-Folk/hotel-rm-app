import io
import logging
from datetime import datetime

import pandas as pd
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.middleware import limiter

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Export"])


@router.post("/export/simulation")
async def export_simulation(data: dict):
    try:
        output = io.BytesIO()

        df_data = []
        for day in data.get("results", []):
            df_data.append({
                "Date": day.get("date_display", day.get("date")),
                "Prix Brut (€)": day.get("gross_price"),
                "Prix Après Remise (€)": day.get("price_after_promo"),
                "Commission (€)": day.get("commission"),
                "Prix Net (€)": day.get("net_price"),
                "Stock": day.get("stock"),
                "Disponibilité": day.get("availability"),
            })

        df = pd.DataFrame(df_data)

        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Détail par jour', index=False)

            summary = data.get("summary", {})
            sim_info = data.get("simulation_info", {})

            summary_data = {
                "Chambre": [sim_info.get("room", "")],
                "Plan Tarifaire": [sim_info.get("plan", "")],
                "Partenaire": [sim_info.get("partner", "Direct")],
                "Période": [f"{sim_info.get('start_date', '')} au {sim_info.get('end_date', '')}"],
                "Nuits": [sim_info.get("nights", 0)],
                "Sous-Total Brut (€)": [summary.get("subtotal_brut", 0)],
                "Remises et Promos (€)": [summary.get("total_discount", 0)],
                "Total Commission (€)": [summary.get("total_commission", 0)],
                "Total Net (€)": [summary.get("total_net", 0)],
            }

            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Résumé', index=False)

        output.seek(0)

        filename = f"simulation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        logger.info(f"Export Excel généré: {filename}")
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )

    except Exception as e:
        logger.error(f"Erreur export Excel: {str(e)}")
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="Erreur lors de l'export")
