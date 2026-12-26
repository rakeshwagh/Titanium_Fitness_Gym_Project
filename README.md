# Titanium Fitness 2.0

Titanium Fitness 2.0 is a gym membership enquiry and demo checkout application.
Visitors can explore membership plans, choose a location and training batch,
provide their contact details, and submit an enquiry.

## Project overview

- **Frontend:** Angular single-page application for plan selection, booking
  details, and demo checkout.
- **Backend:** FastAPI service that validates membership registrations and
  exposes membership-plan and registration endpoints.
- **Membership storage:** Google Apps Script connects the backend to a Google
  Sheet without requiring a Google Cloud project.
- **WhatsApp:** After a registration is saved, the frontend can open WhatsApp
  with a prefilled message to the gym. The user must review and send it.

## Demo limitations

Checkout is simulated and does not process payments. Plan and gym details are
sample data that should be confirmed before use. WhatsApp messages are not sent
automatically, and the project does not include user authentication or an
administrative dashboard.

## Project structure

- [`frontend/`](./frontend/README.md) — Angular application and frontend notes.
- [`backend/`](./backend/README.md) — FastAPI service and Apps Script setup.

The backend reads its integration settings from a local environment file.
Keep credentials and other private values out of source control and out of
frontend files.