import re
import logging
from datetime import datetime, timedelta

import pandas as pd

from app.utils import safe_int

logger = logging.getLogger(__name__)


def parse_sheet_to_structure(df: pd.DataFrame) -> dict:
    hotel_data = {}
    if df.shape[0] < 1:
        return {}

    source_info = str(df.iloc[0, 0]) if df.shape[0] > 0 and df.shape[1] > 0 else "Source inconnue"

    header_row = df.iloc[0].tolist()
    date_cols = []

    for j, col_value in enumerate(header_row):
        if pd.isna(col_value) or j < 3:
            continue

        date_str = None
        try:
            if isinstance(col_value, str) and '/' in col_value:
                day, month, year = col_value.split('/')
                date_str = f"20{year}-{month.zfill(2)}-{day.zfill(2)}"
            elif isinstance(col_value, (datetime, pd.Timestamp)):
                date_str = col_value.strftime('%Y-%m-%d')
            elif isinstance(col_value, (int, float)):
                date_str = (datetime(1899, 12, 30) + timedelta(days=col_value)).strftime('%Y-%m-%d')
            else:
                date_str = pd.to_datetime(str(col_value), dayfirst=True).strftime('%Y-%m-%d')

            if date_str and date_str.startswith('20'):
                date_cols.append({'index': j, 'date': date_str})
        except Exception as e:
            logger.warning(f"Impossible de parser la date {col_value}: {e}")
            continue

    current_room = None
    current_stock_data = {}

    for i in range(1, df.shape[0]):
        row = df.iloc[i].tolist()

        if all(pd.isna(cell) for cell in row[:3]):
            continue

        if pd.notna(row[0]) and str(row[0]).strip():
            current_room = str(row[0]).strip()

        if not current_room:
            continue

        if current_room not in hotel_data:
            hotel_data[current_room] = {'stock': {}, 'plans': {}}

        descriptor = str(row[2]).strip().lower() if pd.notna(row[2]) else ""

        if 'left for sale' in descriptor:
            current_stock_data = {}
            for dc in date_cols:
                if dc['index'] < len(row):
                    stock_value = row[dc['index']]
                    current_stock_data[dc['date']] = safe_int(stock_value)
            hotel_data[current_room]['stock'] = current_stock_data

        elif 'price' in descriptor and current_stock_data:
            plan_name = str(row[1]).strip() if pd.notna(row[1]) else "UNNAMED_PLAN"

            if plan_name not in hotel_data[current_room]['plans']:
                hotel_data[current_room]['plans'][plan_name] = {}

            for dc in date_cols:
                if dc['index'] < len(row):
                    price_value = row[dc['index']]
                    try:
                        if pd.notna(price_value):
                            price_str = str(price_value).replace(',', '.')
                            price_clean = re.sub(r'[^\d.]', '', price_str)
                            hotel_data[current_room]['plans'][plan_name][dc['date']] = float(price_clean)
                        else:
                            hotel_data[current_room]['plans'][plan_name][dc['date']] = None
                    except (ValueError, TypeError) as e:
                        logger.warning(f"Erreur conversion prix {price_value}: {e}")
                        hotel_data[current_room]['plans'][plan_name][dc['date']] = None

    logger.info(f"Parsing terminé: {len(hotel_data)} chambres, {len(date_cols)} dates")
    return {
        'report_generated_at': source_info,
        'rooms': hotel_data,
        'dates_processed': [dc['date'] for dc in date_cols],
    }
