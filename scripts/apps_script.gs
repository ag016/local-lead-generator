/**
 * Local Lead Generator — Google Sheets bridge.
 *
 * Deploy as a web app (Execute as: Me, Who has access: Anyone) and put the
 * /exec URL in GOOGLE_SHEETS_WEBAPP_URL.
 *
 * GET  -> returns every row as JSON
 * POST -> upserts one row, keyed by Phone (falls back to Name)
 */

var SHEET_NAME = 'Leads';
var KEY_FIELD = 'Phone';
var FALLBACK_KEY_FIELD = 'Name';

function getSheet_() {
  var spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = spreadsheet.getSheetByName(SHEET_NAME);
  if (!sheet) {
    sheet = spreadsheet.insertSheet(SHEET_NAME);
  }
  return sheet;
}

function readHeaders_(sheet) {
  var lastColumn = sheet.getLastColumn();
  if (lastColumn === 0) return [];
  return sheet.getRange(1, 1, 1, lastColumn).getValues()[0].map(String);
}

function ensureHeaders_(sheet, keys) {
  var headers = readHeaders_(sheet);
  if (headers.length === 0) {
    sheet.getRange(1, 1, 1, keys.length).setValues([keys]);
    return keys;
  }

  var missing = keys.filter(function (key) {
    return headers.indexOf(key) === -1;
  });

  if (missing.length > 0) {
    sheet.getRange(1, headers.length + 1, 1, missing.length).setValues([missing]);
    headers = headers.concat(missing);
  }

  return headers;
}

function doGet() {
  var sheet = getSheet_();
  var values = sheet.getDataRange().getValues();
  if (values.length < 2) {
    return json_({ ok: true, rows: [] });
  }

  var headers = values[0].map(String);
  var rows = [];
  for (var row = 1; row < values.length; row++) {
    var item = {};
    for (var column = 0; column < headers.length; column++) {
      item[headers[column]] = values[row][column];
    }
    rows.push(item);
  }
  return json_({ ok: true, rows: rows });
}

function doPost(event) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(10000);

    var data = JSON.parse(event.postData.contents);
    var keys = Object.keys(data);
    if (keys.length === 0) {
      return json_({ ok: false, error: 'empty payload' });
    }

    var sheet = getSheet_();
    var headers = ensureHeaders_(sheet, keys);

    // Re-read headers: ensureHeaders_ may have added columns.
    headers = readHeaders_(sheet);

    var keyName = headers.indexOf(KEY_FIELD) !== -1 ? KEY_FIELD : FALLBACK_KEY_FIELD;
    var keyValue = String(data[keyName] || '').trim();
    var rowValues = headers.map(function (header) {
      return data[header] === undefined || data[header] === null ? '' : data[header];
    });

    var lastRow = sheet.getLastRow();
    if (keyValue && lastRow > 1) {
      var keyColumn = headers.indexOf(keyName) + 1;
      var existing = sheet.getRange(2, keyColumn, lastRow - 1, 1).getValues();
      for (var index = 0; index < existing.length; index++) {
        if (String(existing[index][0]).trim() === keyValue) {
          sheet.getRange(index + 2, 1, 1, headers.length).setValues([rowValues]);
          return json_({ ok: true, updated: true });
        }
      }
    }

    sheet.appendRow(rowValues);
    return json_({ ok: true, created: true });
  } catch (error) {
    return json_({ ok: false, error: String(error) });
  } finally {
    lock.releaseLock();
  }
}

function json_(payload) {
  return ContentService
    .createTextOutput(JSON.stringify(payload))
    .setMimeType(ContentService.MimeType.JSON);
}
