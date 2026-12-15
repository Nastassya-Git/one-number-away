# One Number Away

![tests](https://github.com/Nastassya-Git/one-number-away/actions/workflows/tests.yml/badge.svg)

> **Deliberately vulnerable:** run on your own computer only. All data is fake.

Changing one number in a web address let one customer read, edit and delete another customer's invoices. This project shows the attack, the fix, and a checker that finds the flaw automatically.

The flaw is called **BOLA** (Broken Object Level Authorization) or **IDOR**. It is number 1 on the OWASP API Security Top 10 (2023).

## Results

| Page | Before the fix | After the fix |
|---|---|---|
| View an invoice | UNSAFE | SAFE |
| Edit an invoice | UNSAFE | SAFE |
| Delete an invoice | UNSAFE | SAFE |

![Checker results](images/checker-results.png)

## The attack

Bob is logged in and asks for invoice 1, which belongs to Alice:

![Bob reads Alice's invoice](images/bob-reads-alice.png)

## The fix

The app checked that Bob was logged in, but not that the invoice was his. One shared check now protects all three pages:

```python
if invoice is None or invoice["owner"] != user:
    raise HTTPException(status_code=404, detail="Invoice not found")
```

![Bob is blocked](images/bob-blocked.png)

## Run it

```
pip install -r requirements.txt
python checker.py vulnerable_app
python checker.py fixed_app
python -m pytest
```

## What I learned

- Authentication means being logged in. Authorization means only accessing what you are allowed to. The app checked the first but forgot the second.
- One shared check is safer than three separate ones, because it is simpler and there is less chance of forgetting one page.

Full details are in [REPORT.md](REPORT.md).