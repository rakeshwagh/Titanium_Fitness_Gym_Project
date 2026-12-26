# Backend setup

## Google Sheets without a Google Cloud project

The backend writes membership records through a Google Apps Script web app and
does not use Google Cloud credentials or enable the Google Sheets API.

1. Create or open the destination Google Sheet.
2. In the sheet, open **Extensions > Apps Script** and replace the editor
   contents with `apps_script/Code.gs`.
3. In Apps Script **Project Settings > Script properties**, add:
   - `SPREADSHEET_ID`: the ID from the Sheet URL.
   - `API_SECRET`: a long random secret shared only with the backend.
4. Deploy **New deployment > Web app**. Set **Execute as** to your account and
   **Who has access** to **Anyone**, then deploy and authorize access to Sheets.
   The Apps Script secret is required because the web app URL is publicly
   reachable.
5. Copy the deployed `/exec` URL into `GOOGLE_APPS_SCRIPT_URL` and set the
   matching `API_SECRET` as `GOOGLE_APPS_SCRIPT_SECRET` in the backend
   environment. Do not put this secret in Angular or commit it.
6. Configure the backend and start FastAPI:
   ```powershell
   cd backend
   Copy-Item .env.example .env
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
   Set the two Apps Script environment values in `.env` before starting the
   server.

The script creates the `Memberships` worksheet and header row when needed.
Redeploy the Apps Script web app after changing its code.

## API and WhatsApp behavior

The Angular app sends completed demo registrations to
`POST /api/v1/memberships/register`; the backend validates the selected plan and
writes the resulting record to the sheet. `GET /api/v1/memberships/plans`
returns the same plan IDs and prices used by the demo UI.

WhatsApp personal accounts do not provide an official API for sending messages
automatically. After a successful registration, the UI offers a `wa.me` link
with the gym enquiry prefilled. The user must open WhatsApp and press **Send**.
Automated backend delivery requires WhatsApp Business Platform and is
intentionally not configured here.
