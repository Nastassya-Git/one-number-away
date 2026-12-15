# Security Report: One Number Away

**Date:** 15 December 2026
**Tested by:** Nastassya-Git

## 1. Summary
Any logged-in customer could read, edit and delete another customer's invoices by changing the invoice number. The flaw was fixed and retested.

## 2. Scope
My own demo app, running on my own computer with fake data. No real systems were tested.

## 3. Finding
| | |
|---|---|
| **Name** | Broken Object Level Authorization (BOLA / IDOR) |
| **Severity** | High: easy to do, needs only a normal login |
| **References** | OWASP API1:2023, CWE-639 |
| **Affected** | GET, PUT and DELETE `/invoices/{invoice_id}` |

## 4. Steps to reproduce
1. Run `python -m uvicorn vulnerable_app:app` and open `/docs`.
2. Log in as `bob` with the password `bob-demo`.
3. View invoice `1`. It belongs to Alice, but Bob can see it.
4. Use PUT on invoice `1` with amount `1`. Alice's invoice changes.
5. Use DELETE on invoice `2`. Alice's invoice is deleted.

![Bob edits](images/bob-edits-alice.png)
![Bob deletes](images/bob-deletes-alice.png)

## 5. Impact

In a real company, anyone with a normal customer account could use this flaw.

- **Reading:** they could see other customers' purchases and amounts, which is a privacy breach.
- **Editing:** they could change what someone owes, causing wrong payments and fraud.
- **Deleting:** they could remove invoices, so the company loses financial records.

An employee with a basic account could misuse it too, for example someone angry about being fired whose account still works. The company could lose money and customer trust, and may face legal penalties.

## 6. Fix
All three pages now use one shared check, `get_own_invoice`, which compares the invoice's owner with the logged-in user. The app replies "404 Not Found", so an attacker cannot tell whether the invoice exists.

Random invoice numbers would make guessing harder, but they would not replace this check.

## 7. Retest
| Page | Before | After |
|---|---|---|
| GET | UNSAFE | SAFE |
| PUT | UNSAFE | SAFE |
| DELETE | UNSAFE | SAFE |

Alice could still use her own invoices after the fix.

## 8. Limitations
- The checker is written for this demo app and would need changes for others.
- It tests one invoice and two users.
- It looks for access flaws only, not other types of weakness.