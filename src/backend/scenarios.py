from models import Scenario

SCENARIOS = {
    "trading-inventory": Scenario(
        id="trading-inventory",
        title="商社の在庫管理システム改善",
        background="""
あなたは大手商社のIT部門に所属しています。
現在、在庫管理は古いExcelベースのシステムで運用されており、
現場からは「使いにくい」「ミスが多い」という苦情が絶えません。
上長から在庫管理システムの改善を依頼されました。
""",
        boss_requests=[
            "在庫の入出庫が追いにくいって現場から苦情が来てる。何とかしてくれ。",
            "月末の棚卸作業が大変らしい。もっと楽にできないか？",
            "発注のタイミングがバラバラで、在庫切れや過剰在庫が起きてる。改善してほしい。"
        ]
    )
}


def get_scenario(scenario_id: str) -> Scenario:
    scenario = SCENARIOS.get(scenario_id)
    if not scenario:
        raise ValueError(f"Scenario not found: {scenario_id}")
    return scenario


def list_scenarios() -> list[Scenario]:
    return list(SCENARIOS.values())
