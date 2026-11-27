# Google Sheets bridge

`apps_script.gs` is a small Google Apps Script web app that stores lead rows in a
sheet and upserts them by phone number.

## Deploy

1. Create a Google Sheet.
2. **Extensions → Apps Script**, replace the default file with `apps_script.gs`.
3. Save, then **Deploy → New deployment → Web app**.
   - Execute as: **Me**
   - Who has access: **Anyone**
4. Copy the `/exec` URL into `.env` as `GOOGLE_SHEETS_WEBAPP_URL`.

## How it behaves

- `GET` returns every row as JSON.
- `POST` with a JSON object upserts on the `Phone` column.
- The sheet and header row are created on first write.
- Writes are serialised with `LockService` so two saves cannot interleave.

## Security

Anyone with the URL can read and write the sheet. Treat the URL as a secret: do
not commit it, do not paste it into a public issue, and rotate the deployment if
it leaks.
