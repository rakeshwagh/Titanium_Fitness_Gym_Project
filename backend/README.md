# Backend operations SOP

The backend is a FastAPI application. It validates membership registrations,
stores them through a client-owned Google Apps Script web app, and optionally
submits an owner notification through Apps Script email or WhatsApp Cloud API.

> Registration is recorded with `payment_status=pending`. It does not collect
> or verify online payments. Payment must be confirmed separately by the gym
> until payment gateway integration and server-side verification are in place.

## Requirements

- Python 3.10 or newer (use the same supported version on local and production
  environments).
- A Google account controlled by the client, with Google Sheets and Apps Script
  access.
- Optional: a client-owned Meta Business Portfolio, WhatsApp Business Account,
  active Cloud API number, and approved message template.

## Google Sheets and email Apps Script

The backend accesses Google Sheets without Google Cloud service-account
credentials. Apps Script is also the only email-sending provider used by this
project.

### Create and deploy the Apps Script

1. Create a Google Sheet in the client's Google account. Copy the spreadsheet
   ID from its URL (the text between `/d/` and `/edit`).
2. Open **Extensions > Apps Script** from that Sheet.
3. Replace the editor contents with [`apps_script/Code.gs`](./apps_script/Code.gs)
   and save.
4. Open **Project Settings > Script properties** and add:
   - `SPREADSHEET_ID`: the destination spreadsheet ID.
   - `API_SECRET`: a long, unique random value. Generate one in PowerShell:
     ```powershell
     $bytes = New-Object byte[] 32
     [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
     [Convert]::ToBase64String($bytes)
     ```
   - `OWNER_NOTIFICATION_EMAIL`: the client's owner/staff notification email.
5. In the Apps Script editor, select and run `authorizeOwnerEmail` once. Review
   and grant the requested Sheets/Mail permissions using the client account.
6. Select **Deploy > New deployment > Web app**:
   - **Execute as:** the client account.
   - **Who has access:** Anyone (the endpoint is protected by `API_SECRET`).
   - Deploy and copy the `/exec` URL.
7. After any Apps Script code change, update the deployment to a new version.
   Confirm the active `/exec` deployment contains the latest code.

Never put `API_SECRET` or the `/exec` URL in frontend source. Protect the
client's Google account with MFA and grant access only to staff who need it.

## Local development

Run commands in PowerShell from the repository root:

```powershell
Set-Location .\backend
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Set at least `GOOGLE_APPS_SCRIPT_URL` and `GOOGLE_APPS_SCRIPT_SECRET` in
`backend/.env`, then start the API:

```powershell
uvicorn app.main:app --reload
```

The API normally listens on `http://127.0.0.1:8000`. Health endpoint:
`http://127.0.0.1:8000/health`. Keep `.env` local; it is ignored by source
control. Production secrets must be set using the hosting provider's secret
manager.

Run backend unit tests from `backend/`:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Owner notification setup

Configure one channel at a time using `OWNER_NOTIFICATION_CHANNEL` in the
backend environment. Restart/redeploy FastAPI after changing environment
values.

### Manual WhatsApp (default)

Set `OWNER_NOTIFICATION_CHANNEL=manual`. After registration is saved, the UI
provides a prefilled `wa.me` owner enquiry link. A person still opens WhatsApp
and presses Send. The WhatsApp number in frontend gym data is the manual-link
recipient.

### Email through Google Apps Script

1. Complete Apps Script setup above and set `OWNER_NOTIFICATION_EMAIL` in Script
   Properties. The address is not supplied by the browser or exposed in
   Angular.
2. Set `OWNER_NOTIFICATION_CHANNEL=email` on the backend.
3. Restart the backend and submit a registration.
4. Confirm the owner receives the membership ID, customer contact, selected
   plan, backend plan amount, and payment-pending note.

Apps Script sends email using `MailApp`. Google quotas and account policies
apply. If Apps Script rejects or cannot submit an email, the membership remains
saved, the API reports `owner_notification_status=failed`, and the backend logs
the failure. Check Apps Script executions and the backend logs before retrying.

### WhatsApp Cloud API (optional, implemented but off by default)

1. Use a Meta Business Portfolio and app owned by the client. Follow Meta's
   [Cloud API getting-started guide](https://developers.facebook.com/docs/whatsapp/cloud-api/get-started),
   then create an app with
   the WhatsApp use case and connect the client's WhatsApp Business Account.
2. Add/verify the business sending number and complete any required business
   verification. Record the **Phone Number ID**. The API sending number should
   be distinct from the owner/admin recipient number.
3. In the client's Business Settings, create a system user, assign the app and
   WhatsApp Business Account, and generate a token with the required
   `whatsapp_business_messaging` permission (and
   `whatsapp_business_management` / `business_management` where Meta requires
   them for the selected setup). Store it only in the backend's secret manager.
   Do not use a temporary dashboard test token for production.
4. Add and verify the owner/admin recipient in the WhatsApp account's allowed
   recipients when testing. The recipient must have opted in to receive these
   owner alerts.
5. In WhatsApp Manager, create and get an appropriate **utility** template
   approved. Use this exact name, language, and eight body parameters:
   - Name: `titanium_owner_membership_notice`
   - Language: `en`
   - Body:
     ```text
     New membership enquiry. ID: {{1}}; Customer: {{2}}; Mobile: {{3}}; Email: {{4}}; Plan: {{5}}; Amount: {{6}}; Location ID: {{7}}; Batch ID: {{8}}. Payment status: pending; no online payment was collected.
     ```
   - Keep the placeholders in the same order. Meta controls approval and
     category; use the approved name/language shown in the account.
6. Set these backend environment variables (hosting secret manager in
   production):
   ```env
   OWNER_NOTIFICATION_CHANNEL=whatsapp
   WHATSAPP_ACCESS_TOKEN=<client-owned-system-user-token>
   WHATSAPP_PHONE_NUMBER_ID=<verified-sender-phone-number-id>
   WHATSAPP_API_VERSION=<currently-supported-Graph-API-version>
   WHATSAPP_OWNER_RECIPIENT=<owner-recipient-international-digits>
   WHATSAPP_OWNER_TEMPLATE_NAME=titanium_owner_membership_notice
   WHATSAPP_OWNER_TEMPLATE_LANGUAGE=en
   ```
   Use digits only for the recipient, including country code (for example
   `91...`); do not use `+`, spaces, or hyphens. Set the Graph API version to a
   version currently supported by Meta.
7. Restart FastAPI and submit one test registration. Confirm the template is
   accepted in the WhatsApp chat and inspect the backend response/logs. The
   application reports `accepted` when Meta accepts the API request; that does
   not mean delivered/read. Check message status in Meta if delivery tracking
   is needed.

Meta may charge for delivered business messages based on destination and
message category; rates can change. Review the current
[WhatsApp Business Platform pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing)
and any provider fees before enabling production messaging.

### Turn notifications off

Set `OWNER_NOTIFICATION_CHANNEL=disabled` and restart FastAPI. No owner
notification is sent; membership storage continues as before.

## API behavior and troubleshooting

- `GET /api/v1/memberships/plans` returns backend plan IDs and prices.
- `POST /api/v1/memberships/register` validates the plan and stores the
  membership before attempting owner notification.
- Email/WhatsApp failure does not discard the saved registration. Response
  fields `owner_notification_channel` and `owner_notification_status` identify
  the selected channel and result.
- `owner_notification_status=accepted` means the provider accepted the request,
  not that a human received/read it.
- If registrations fail, verify Apps Script URL, shared secret, Sheet ID,
  deployment version/access, and Apps Script execution logs.
- If an email fails, verify Script Property `OWNER_NOTIFICATION_EMAIL`, grant
  Mail permission via `authorizeOwnerEmail`, and inspect Apps Script executions.
- Email rejection logs include a safe `upstream_error_code`:
  - `OWNER_EMAIL_NOT_CONFIGURED`: add the `OWNER_NOTIFICATION_EMAIL` Script
    Property, then retry the registration notification.
  - `OWNER_EMAIL_SEND_FAILED`: inspect Apps Script **Executions**; verify the
    recipient address, Mail authorization, and account sending quota.
  - `OWNER_EMAIL_INVALID_REQUEST`: backend email subject/body was missing;
    inspect the backend version and logs.
- If WhatsApp fails, verify token validity/permissions, phone-number ID,
  supported API version, recipient format/opt-in, approved template name and
  language, and the eight template parameters.

## Production security and operations

- Use HTTPS for frontend, API, and any externally reachable callback.
- Keep secrets in the hosting secret manager; rotate them if exposed.
- Restrict backend CORS to the production frontend origin.
- Back up the membership Sheet and agree who may access/export personal data.
- Monitor application and Apps Script execution logs; avoid logging access
  tokens or unnecessary customer data.
- The project has no staff authentication, admin dashboard, durable notification
  retry queue, or verified payment processing. Add these before relying on it
  for higher-volume or payment-critical operations.
