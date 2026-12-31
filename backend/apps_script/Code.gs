const HEADERS = [
  "Membership_id",
  "Customer_name",
  "Mobile_number",
  "Email",
  "Membership_type",
  "Membership_amount",
  "Currency",
  "Payment_status",
  "Registration_status",
  "Membership_start_date",
  "Membership_end_date",
  "Registration_date",
  "Whatsapp_consent",
  "Location_id",
  "Batch_id"
];

function doPost(event) {
  try {
    const request = JSON.parse(event.postData.contents);
    const expectedSecret = PropertiesService.getScriptProperties().getProperty("API_SECRET");
    if (!expectedSecret || request.secret !== expectedSecret) {
      return jsonResponse({
        success: false,
        error_code: "UNAUTHORIZED",
        message: "Unauthorized"
      });
    }

    const spreadsheetId = PropertiesService.getScriptProperties().getProperty("SPREADSHEET_ID");
    if (!spreadsheetId) {
      throw new Error("SPREADSHEET_ID script property is missing");
    }
    const sheet = getMembershipSheet(spreadsheetId);
    const data = request.data || {};

    switch (request.action) {
      case "append_membership":
        sheet.appendRow(sheetHeaders(sheet).map(function (header) {
          return data.membership[normalizeHeader(header)] || "";
        }));
        return jsonResponse({ success: true });
      case "send_owner_email":
        return sendOwnerEmail(data);
      case "get_memberships":
        return jsonResponse({ success: true, memberships: getMemberships(sheet) });
      case "update_membership":
        return jsonResponse(updateMembership(sheet, data));
      case "delete_membership":
        return jsonResponse(deleteMembership(sheet, data.membership_id));
      default:
        return jsonResponse({ success: false, message: "Unknown action" });
    }
  } catch (error) {
    console.error(error);
    return jsonResponse({
      success: false,
      error_code: "SCRIPT_OPERATION_FAILED",
      message: "Apps Script operation failed"
    });
  }
}

function sendOwnerEmail(data) {
  const recipient = PropertiesService.getScriptProperties()
    .getProperty("OWNER_NOTIFICATION_EMAIL");
  const subject = String(data.subject || "").trim();
  const body = String(data.body || "").trim();
  if (!recipient) {
    return jsonResponse({
      success: false,
      error_code: "OWNER_EMAIL_NOT_CONFIGURED",
      message: "Owner email is not configured in Apps Script"
    });
  }
  if (!subject || !body) {
    return jsonResponse({
      success: false,
      error_code: "OWNER_EMAIL_INVALID_REQUEST",
      message: "Email subject or body is missing"
    });
  }
  try {
    MailApp.sendEmail({ to: recipient, subject: subject, body: body });
  } catch (error) {
    console.error("Owner email submission failed", error.name);
    return jsonResponse({
      success: false,
      error_code: "OWNER_EMAIL_SEND_FAILED",
      message: "MailApp could not submit the owner email"
    });
  }
  return jsonResponse({ success: true });
}

function authorizeOwnerEmail() {
  MailApp.getRemainingDailyQuota();
}

function getMembershipSheet(spreadsheetId) {
  const spreadsheet = SpreadsheetApp.openById(spreadsheetId);
  let sheet = spreadsheet.getSheetByName("Memberships");
  if (!sheet) {
    sheet = spreadsheet.insertSheet("Memberships");
  }

  if (sheet.getLastRow() === 0) {
    sheet.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]);
  } else {
    const existingHeaders = sheetHeaders(sheet);
    HEADERS.forEach(function (header) {
      const normalizedHeader = normalizeHeader(header);
      const existingIndex = existingHeaders.map(normalizeHeader).indexOf(normalizedHeader);
      if (existingIndex === -1) {
        sheet.getRange(1, sheet.getLastColumn() + 1).setValue(header);
        existingHeaders.push(header);
      } else if (existingHeaders[existingIndex] !== header) {
        sheet.getRange(1, existingIndex + 1).setValue(header);
        existingHeaders[existingIndex] = header;
      }
    });
  }
  return sheet;
}

function sheetHeaders(sheet) {
  if (sheet.getLastColumn() === 0) {
    return [];
  }
  return sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
}

function normalizeHeader(header) {
  return String(header || "").trim().toLowerCase();
}

function getMemberships(sheet) {
  const values = sheet.getDataRange().getValues();
  if (values.length < 2) {
    return [];
  }
  const headers = values[0];
  return values.slice(1).map(function (row) {
    const membership = {};
    headers.forEach(function (header, index) {
      membership[normalizeHeader(header)] = row[index] === null ? "" : String(row[index]);
    });
    return membership;
  });
}

function updateMembership(sheet, data) {
  const values = sheet.getDataRange().getValues();
  const headers = values[0];
  const idColumn = headers.map(normalizeHeader).indexOf("membership_id");
  for (let index = 1; index < values.length; index += 1) {
    if (String(values[index][idColumn]) === String(data.membership_id)) {
      Object.keys(data.updates || {}).forEach(function (key) {
        const column = headers.map(normalizeHeader).indexOf(normalizeHeader(key));
        if (column !== -1 && key !== "membership_id") {
          sheet.getRange(index + 1, column + 1).setValue(data.updates[key]);
        }
      });
      return { success: true, updated: true };
    }
  }
  return { success: true, updated: false };
}

function deleteMembership(sheet, membershipId) {
  const values = sheet.getDataRange().getValues();
  const idColumn = values[0].map(normalizeHeader).indexOf("membership_id");
  for (let index = 1; index < values.length; index += 1) {
    if (String(values[index][idColumn]) === String(membershipId)) {
      sheet.deleteRow(index + 1);
      return { success: true, deleted: true };
    }
  }
  return { success: true, deleted: false };
}

function jsonResponse(value) {
  return ContentService
    .createTextOutput(JSON.stringify(value))
    .setMimeType(ContentService.MimeType.JSON);
}
