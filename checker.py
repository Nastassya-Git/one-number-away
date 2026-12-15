"""Finds BOLA/IDOR flaws by attacking every invoice page as the wrong user.

Usage: python checker.py vulnerable_app
"""
import copy
import importlib
import sys

from fastapi.testclient import TestClient

ALICES_INVOICE = 1


def login(client, name):
    reply = client.post("/login", data={"username": name, "password": f"{name}-demo"})
    reply.raise_for_status()
    return {"Authorization": f"Bearer {reply.json()['access_token']}"}


def find_invoice_pages(app):
    """Read the app's own documentation to find every page that takes an invoice number."""
    pages = []
    for path, methods in app.openapi()["paths"].items():
        if "{invoice_id}" in path:
            for method, details in methods.items():
                # Fill any other required boxes (such as amount) with 1.
                extra = {p["name"]: 1 for p in details.get("parameters", [])
                         if p["in"] == "query" and p.get("required")}
                pages.append((method.upper(), path, extra))
    return pages


def check(module_name):
    """Return a list of (method, path, result) for one app."""
    module = importlib.import_module(module_name)
    client = TestClient(module.app)
    alice, bob = login(client, "alice"), login(client, "bob")
    original = copy.deepcopy(module.INVOICES)

    def visit(method, path, extra, who):
        # Start from fresh data, so one attack cannot affect the next.
        module.INVOICES.clear()
        module.INVOICES.update(copy.deepcopy(original))
        url = path.replace("{invoice_id}", str(ALICES_INVOICE))
        return client.request(method, url, params=extra, headers=who).status_code

    results = []
    for method, path, extra in find_invoice_pages(module.app):
        owner_allowed = visit(method, path, extra, alice) < 400
        attacker_allowed = visit(method, path, extra, bob) < 400
        if attacker_allowed:
            result = "UNSAFE"
        elif not owner_allowed:
            result = "BROKEN"  # even the real owner is locked out
        else:
            result = "SAFE"
        results.append((method, path, result))

    module.INVOICES.clear()
    module.INVOICES.update(original)
    return results


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python checker.py vulnerable_app")
    results = check(sys.argv[1])
    print(f"\nChecking {sys.argv[1]}: can Bob use Alice's invoice?\n")
    for method, path, result in results:
        print(f"  {result:<7} {method:<7} {path}")
    problems = sum(result != "SAFE" for _, _, result in results)
    print(f"\n{problems} problem(s) found in {len(results)} page(s)\n")
    sys.exit(1 if problems or not results else 0)