from pathlib import Path
import ast
p = Path("tests/ui/test_transaction_page.py")
s = p.read_text(encoding="utf-8-sig")
old = """            v.open_edit(created["id"])
            assert v.field_value(field) == original"""
new = """            v.page.reload(wait_until="domcontentloaded")
            v.open_edit(created["id"])
            expect(v.input_for(field)).to_have_value(original, timeout=20000)"""
assert s.count(old) == 1, "Expected exact negative financial assertion; no changes made"
s = s.replace(old, new)
ast.parse(s)
p.write_text(s, encoding="utf-8")
print("Financial persistence assertion updated")
