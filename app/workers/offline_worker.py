# Worker проверки офлайн чеков
# Файл:
# Plain Text
# app/workers/offline_worker.py
# Каждые:5 минут делает:
#
# 1. найти offline_receipts
# 2. опросить Cashalot
# 3. получить фискальный номер
# 4. обновить запись
# 5. обновить Dilovod remark
# ________________________________________
