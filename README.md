# Titanium Fitness 2.0

Membership enquiry website for Titanium Fitness 2.0. The Angular frontend
collects a member's plan and contact details; the FastAPI backend validates the
registration, stores it in Google Sheets through Google Apps Script, and can
notify the gym owner by manual WhatsApp link, email, or WhatsApp Cloud API.

> **Payment status:** Registrations use `payment_status=pending`. The application
> does not collect or verify online payments. Do not describe a registration as
> paid until a payment gateway and server-side payment verification are
> implemented.

## Client setup and launch SOP

Complete these steps in order. The client should own the domain, hosting,
Google account/Sheet, WhatsApp Business assets, and production credentials.

### 1. Confirm business information

Before going live, the client must confirm:

- Gym name, address, contact numbers, location list, batches, and trainer data.
- The plan names and prices in `frontend/src/app/core/data/gym-data.json` and
  `backend/app/services/membership_plans.py`. Keep both plan ID/price lists
  aligned.
- Privacy notice, customer data access, and retention period.
- Owner notification channel and recipient (see [notification setup](#4-set-owner-notifications)).

Current configured plan prices:

| Plan group | Plan | Price |
| --- | --- | ---: |
| Personal Training | Starter — 12 sessions | ₹5,999 |
| Personal Training | Popular — 24 sessions | ₹9,499 |
| Personal Training | Premium — 36 sessions | ₹14,999 |
| Personal Training | Elite — 48 sessions | ₹18,999 |
| Membership Pass | Day Pass — 1 session | ₹200 |
| Membership Pass | Week Pass | ₹899 |
| Cardio Included | 1 month | ₹1,999 |
| Cardio Included | 3 months | ₹5,499 |
| Cardio Included | 6 months | ₹8,499 |
| Cardio Included | 12 months | ₹11,999 |
| Without Cardio | Monthly | ₹1,499 |
| Without Cardio | Quarterly | ₹3,999 |
| Without Cardio | Half yearly | ₹6,499 |
| Without Cardio | Annual | ₹9,999 |

### 2. Prepare Google Sheets storage

1. Create a Google Sheet in an account controlled by the client.
2. Deploy `backend/apps_script/Code.gs` as a Google Apps Script web app. Detailed
   steps, including the required Script Properties, are in
   [backend setup](./backend/README.md#google-sheets-and-email-apps-script).
3. Configure `GOOGLE_APPS_SCRIPT_URL` and `GOOGLE_APPS_SCRIPT_SECRET` in the
   backend environment.

### 3. Deploy the application

1. Deploy the Angular app from `frontend/` and the FastAPI app from `backend/`
   to HTTPS hosting controlled by the client.
2. Set `FRONTEND_URL` to the production frontend origin and configure the
   hosting/reverse proxy so `/api/v1` reaches FastAPI.
3. Configure secrets only in the backend hosting environment. Never put them
   in Angular configuration, source code, screenshots, or public tickets.
4. Follow local setup and smoke-test commands in the
   [frontend](./frontend/README.md#run-locally) and
   [backend](./backend/README.md#local-development) SOPs.

### 4. Set owner notifications

Set `OWNER_NOTIFICATION_CHANNEL` in the **backend** environment:

| Value | Behavior |
| --- | --- |
| `manual` | Default. Registration is saved and the UI offers a prefilled WhatsApp link; a person presses Send. |
| `disabled` | No owner notification is attempted. |
| `email` | FastAPI asks the existing Apps Script web app to send an email using `MailApp`. |
| `whatsapp` | FastAPI submits an approved template message using WhatsApp Cloud API. |

Email and WhatsApp setup, credentials, approved template format, and test steps
are in the [backend notification SOP](./backend/README.md#owner-notification-setup).
Owner notifications include the selected plan and backend-validated price.
WhatsApp Cloud API message acceptance does not guarantee delivery; check Meta
message status in the client account.

### 5. Production acceptance checklist

- [ ] Production site uses HTTPS and the intended domain.
- [ ] Every plan displays the agreed name, session/duration, and INR amount.
- [ ] A test registration reaches the correct Google Sheet with the correct plan
      amount and payment-pending status.
- [ ] The chosen owner notification channel works and reports failures clearly.
- [ ] WhatsApp recipient has opted in and the approved template matches the
      template name, language, and parameter order in backend configuration.
- [ ] Privacy notice and data retention/access responsibilities are agreed.
- [ ] Client has access to hosting, domain/DNS, Google Apps Script, Meta
      Business, source repository, and recovery methods.
- [ ] Backups and an operational contact are documented.
- [ ] Payment-pending wording is visible; no payment is claimed before
      verification.

## Project structure

- [`frontend/`](./frontend/README.md) — Angular UI and local run instructions.
- [`backend/`](./backend/README.md) — FastAPI, Apps Script, notification
  configuration, and operations.

## Known limitations

- Online payment is not collected; no payment gateway is connected.
- Membership storage is a Google Sheet accessed via Apps Script, not a
  production database.
- There is no staff login, admin dashboard, automated retry queue, or customer
  account portal.
- WhatsApp Cloud API is implemented but off unless explicitly configured.
