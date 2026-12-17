# Demo script (about 5 minutes)

**Before you start:** run `npm run demo:reset`, then `npm run demo`, and open the web app.
Have a photo of a paper bill ready if you have a Gemini key.

## 1. Dashboard (45 s)
- "This is a shop's books at a glance: revenue collected, money still to collect, customers and
  low-stock items."
- Point at **Billed vs. Collected** (six months of history) and **Money to Collect**, which
  groups dues by how old they are.

## 2. Create a GST invoice (1 min)
- Click **New Invoice**, pick **Pacific Imports** (based in Delhi) and add two items.
- "GST is worked out automatically. This customer is outside Maharashtra, so the voucher uses
  IGST instead of CGST + SGST."
- Click **Create & Send to Tally**. Then open **Sync Queue** to show the Tally voucher it queued.

## 3. Scan a paper bill (45 s, needs a Gemini key)
- On **New Invoice**, click **Upload Bill** and pick the photo.
- "Gemini reads the handwritten bill and fills in the items." Then click **Use Extracted Items**.

## 4. Talk to your books (1 min)
Open **Assistant** and type or say (mic button, Chrome/Edge):
- `What needs reordering?`
- `Top 5 overdue customers`
- `Create invoice for Mehta Traders amount 5900`, then check that it appears on the dashboard
- `Record payment received from Crescent Foods rs 5000`

## 5. Collect money (45 s)
- Go to **Customers**. Crescent Foods is overdue.
- Click **Remind**, choose **WhatsApp**, and click **Send via WhatsApp**. WhatsApp opens with the message
  already written.
- Click **Pay** to record a part payment, and watch the balance and dashboard update.

## 6. Stock (30 s)
- Go to **Inventory**, then click **Reorder all** to download a purchase order for low-stock items.
- Edit a stock count to show it saves.

## If something goes wrong
- **Red "Can't reach the backend" banner:** the API isn't running. Restart `npm run demo`.
- **Assistant says "Basic mode":** there's no Gemini key. Commands still work, but bill scanning doesn't.
- **Data looks messy after practice runs:** run `npm run demo:reset`.
