import json
from pathlib import Path

def test_contracts_exist_after_export():
    # This test assumes you ran: python -m scripts.export_contracts
    p = Path("contracts/project_state.schema.json")
    assert p.exists()
    schema = json.loads(p.read_text(encoding="utf-8"))
    assert schema.get("type") == "object"
