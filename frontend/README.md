# Titanium Fitness 2.0 — Angular demo

A responsive Angular membership enquiry prototype connected to a FastAPI backend.

## Included
- Home page with black/yellow fitness theme
- Three-month and six-month sample plans
- Location, batch, timing and trainer selection (sample data)
- Customer details form with validation
- Demo checkout (no payment gateway and no money is charged)
- Membership checkout posts registrations to the backend, which saves them in Google Sheets through Google Apps Script.
- A `wa.me` link opens a pre-filled gym enquiry. A person must press Send.

## Run locally
1. Install Node.js 20.19+ (or 22.12+) and a compatible npm version.
2. Extract this project.
3. Open a terminal in the project folder.
4. Run:
   ```bash
   npm install
   npm start
   ```
5. Start the backend and configure Apps Script as described in [backend setup](../backend/README.md).
6. Open the local URL shown by Angular CLI (usually http://localhost:4200).

## Important: replace sample business data
Edit `src/app/core/data/gym-data.json`:
- Confirm actual plan prices with the gym owner.
- Confirm branch/location list.
- Confirm batch timings, seats, trainer names.
- Replace `whatsappNumber` with the intended recipient number in international digits only, e.g. 91 followed by the 10-digit Indian mobile number. Do not include `+`, spaces or hyphens.

The plan prices and trainers in this starter are placeholders, not verified Titanium Fitness prices or staff details.

## WhatsApp behavior
Personal WhatsApp accounts do not offer an official API for automatic outbound messages. The app generates an official `wa.me` click-to-chat link after a membership is saved; opening WhatsApp and pressing **Send** remains a manual user action. Automatic messaging requires WhatsApp Business Platform.

## Demo and privacy notes
- The checkout is simulated. It does not collect money and must not be presented as a real payment.
- sessionStorage is temporary and browser-specific. It is not a central customer database.
- This starter does not include authentication, admin dashboard, real payment processing, or a permanent member database.
- Before collecting real customer data, publish a privacy notice and agree with the owner on who can access enquiries and how long they are retained.
- The gym address is based on the address supplied during planning; confirm it with the owner before publishing.
