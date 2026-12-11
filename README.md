# Cashalot Gateway

Шлюз интеграции между Dilovod и Cashalot.

Назначение проекта:

- получение WebHook от Dilovod
- обработка документов Розничная продажа (`documents.retailReport`)
- обработка документов Возврат от покупателя (`documents.saleReturn`)
- выбор необходимого экземпляра Cashalot по предпринимателю
- автоматическое открытие смены
- регистрация фискального чека
- контроль офлайн-чеков
- обновление статуса фискализации в Dilovod
- журналирование всех операций

---

# Архитектура

```text
Dilovod
   |
   | WebHook
   v
FastAPI
   |
   v
FiscalizationService
   |
   +---- Dilovod API
   |
   +---- Cashalot COM API
   |
   +---- PostgreSQL