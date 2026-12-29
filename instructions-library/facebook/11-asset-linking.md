---
module: 11-asset-linking
status: tested on a real setup 2026-12-09
time: ~20-40 min
who: portfolio admin
---

# 11. Linking assets

## Why
Claude works with a chain: page ↔ Instagram ↔ ad account ↔ dataset ↔ catalog. All the links must belong to one portfolio (or be added to it as partner assets) and be connected to each other.

## Requirements
- Module 10 is done.
- Admin access to every asset.

## Steps
### Facebook page
1. Business Settings → Accounts → **Pages** → Add → "Add a Page" if you own it, or "Request access" if it belongs to another portfolio.
2. To move a page from another portfolio, for example between two of your own: in the new portfolio open Pages → Add → existing page, accept the terms and, if the page has a linked Instagram, log in to Instagram (the owner does this). Tested 12.2026: the page and Instagram moved together, stayed linked, and the page tokens and calendar posting kept working.
   - After the move, Instagram may show that a login is needed in the new portfolio. The owner logs in once.
   - If something won't move, the owner removes the page from the old portfolio and then adds it to the new one.

### Instagram
3. The Instagram account must be **professional** (business or creator): Instagram → Settings → Account type.
4. Business Settings → Accounts → **Instagram accounts** → Add → log in to Instagram (the account owner types the password).
5. Link Instagram to the page: Pages → your page → Connected assets (or in the page settings: Linked accounts → Instagram). You should see "1 asset is connected to this Facebook Page".

### Ad account
6. Accounts → **Ad accounts** → Add → add an existing one or create a new one. Check the currency and time zone, they can't be changed later.
7. Add a payment method (Billing & payments).

### Dataset and catalog (if you need them)
8. Data sources → **Datasets** → Add. Name it "Company - site". Connect it to the ad account (Connected assets).
9. Data sources → **Catalogs** → Add, then connect the dataset and the ad account.

### People's permissions
10. For each asset: Assign people → give **Full control / Manage** to the person who will connect Claude.

## Check
- Through the posts connector (`meta_list_accounts`) Claude sees each page with its Instagram, and the IDs match your setup record.
- Pages → your page → Connected assets shows Instagram, the ad account and the dataset.
- The person from module 20 sees all the assets with full permissions.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| The page can't be added | It's in another portfolio | Request access or move it (step 2) |
| Instagram won't link | It's a personal account | Switch it to professional |
| After a move Instagram asks for a login or disappears | The portfolio isn't logged in to that Instagram yet | The owner logs in (step 4) and links it again if needed (step 5) |

## Add to your setup record
IDs of the page, Instagram, ad account, dataset and catalog.
