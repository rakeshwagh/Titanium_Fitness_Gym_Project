# Frontend SOP

Angular single-page app for Titanium Fitness membership enquiries. It displays
the plan catalogue, collects customer/plan details, and calls the FastAPI
backend. The backend owns plan validation, registration storage, and configured
owner notifications.

> Registration does not collect or verify online payments. Payment status is
> pending until confirmed directly with the gym.

## Requirements

- Node.js 20.19+ or 22.12+ and a compatible npm version.
- FastAPI backend and Google Apps Script configured as described in the
  [backend SOP](../backend/README.md).

## Run locally

From PowerShell:

```powershell
Set-Location .\frontend
npm install
npm start
```

Open the URL printed by Angular CLI (typically `http://localhost:4200`). Start
the backend separately. Development API requests use `proxy.conf.json` and
target `http://127.0.0.1:8000`.

Build the production frontend:

```powershell
npm run build
```

The generated site is in `dist/titanium-fitness`. Configure the production web
server to serve the Angular single-page routes and proxy `/api/v1` to the
FastAPI service.

## Business data

Review `src/app/core/data/gym-data.json` before launch:

- Gym identity, address, phone, and manual WhatsApp-link recipient.
- Locations, available training batches, seats, and trainer descriptions.
- Membership plan names, category/session or duration label, prices, and
  feature descriptions.

Plan IDs and authoritative prices must match
`backend/app/services/membership_plans.py`. Update both when the gym changes a
plan; the backend price is used for registration and owner notifications.
Current customer-confirmed plan prices are listed in the [root handover
SOP](../README.md#1-confirm-business-information).

## Notification behavior

The notification channel is selected on the backend using
`OWNER_NOTIFICATION_CHANNEL`; do not add provider tokens or email secrets to
Angular:

- `manual`: displays a prefilled WhatsApp link and requires a person to press
  Send.
- `email`: backend submits owner email through Google Apps Script.
- `whatsapp`: backend submits an approved WhatsApp Cloud API template.
- `disabled`: sends no owner notification.

The UI shows the notification result returned by the backend. `accepted` means
the provider accepted the request; it is not proof of final delivery.

## Before production

- Verify customer-facing plan prices and all gym details with the owner.
- Confirm HTTPS hosting, production API routing, and the allowed backend CORS
  origin.
- Publish a privacy notice and agree on access/retention of customer data.
- Verify the payment-pending notice remains visible. This app has no online
  payment gateway or payment verification.
- Test one registration per plan family and confirm the stored price and
  selected owner-notification behavior.
