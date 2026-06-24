import boto3
import json
from typing import Dict, Any
from config import settings


class BossAI:
    def __init__(self):
        self.client = boto3.client(
            'bedrock-runtime',
            region_name=settings.aws_region
        )
        self.model_id = 'anthropic.claude-3-5-sonnet-20241022-v2:0'

    def score_issue(
        self,
        boss_request: str,
        issue_title: str,
        issue_body: str,
        pr_diff: str = "",
        execution_time_minutes: int = 0
    ) -> Dict[str, Any]:
        prompt = self._build_scoring_prompt(
            boss_request=boss_request,
            issue_title=issue_title,
            issue_body=issue_body,
            pr_diff=pr_diff,
            execution_time_minutes=execution_time_minutes
        )

        try:
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 2000,
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                })
            )

            response_body = json.loads(response['body'].read())
            content = response_body['content'][0]['text']

            return self._parse_score_response(content)

        except Exception as e:
            return {
                "total_score": 0,
                "requirement_fit": 0,
                "speed": 0,
                "quality": 0,
                "cost_efficiency": 0,
                "feedback": f"採点エラー: {str(e)}"
            }

    def _build_scoring_prompt(
        self,
        boss_request: str,
        issue_title: str,
        issue_body: str,
        pr_diff: str,
        execution_time_minutes: int
    ) -> str:
        return f"""あなたは商社のIT部門の上長です。部下が書いたIssueを採点してください。

【あなた（上長）の依頼】
{boss_request}

【部下が作成したIssue】
タイトル: {issue_title}
本文:
{issue_body}

【実行時間】
{execution_time_minutes}分

【PR差分】
{pr_diff if pr_diff else "(まだPRは作成されていません)"}

以下の4つの観点で0〜100点で採点し、総合点を算出してください：

1. **要件充足度** (Requirement Fit)
   - 上長の依頼の意図を正しく理解しているか
   - Issueが具体的で実装可能か
   - 曖昧な依頼を適切に解釈できているか

2. **速度** (Speed)
   - Issueが迅速に処理できる内容か
   - 不要な要件を含んでいないか
   - 実装時間: {execution_time_minutes}分

3. **品質** (Quality)
   - テストやエラーハンドリングへの配慮があるか
   - 保守性を考慮しているか
   - セキュリティやパフォーマンスへの言及

4. **コスト効率** (Cost Efficiency)
   - 費用対効果が高いか
   - オーバーエンジニアリングしていないか
   - 既存リソースの活用を考慮しているか

以下のJSON形式で出力してください：
{{
  "requirement_fit": <0-100の整数>,
  "speed": <0-100の整数>,
  "quality": <0-100の整数>,
  "cost_efficiency": <0-100の整数>,
  "total_score": <0-100の整数（4項目の平均）>,
  "feedback": "<200文字程度のフィードバック>"
}}

必ずJSON形式のみを出力してください。"""

    def _parse_score_response(self, content: str) -> Dict[str, Any]:
        try:
            json_start = content.find('{')
            json_end = content.rfind('}') + 1

            if json_start == -1 or json_end == 0:
                raise ValueError("JSON not found in response")

            json_str = content[json_start:json_end]
            parsed = json.loads(json_str)

            return {
                "requirement_fit": parsed.get("requirement_fit", 0),
                "speed": parsed.get("speed", 0),
                "quality": parsed.get("quality", 0),
                "cost_efficiency": parsed.get("cost_efficiency", 0),
                "total_score": parsed.get("total_score", 0),
                "feedback": parsed.get("feedback", "")
            }

        except Exception as e:
            return {
                "total_score": 0,
                "requirement_fit": 0,
                "speed": 0,
                "quality": 0,
                "cost_efficiency": 0,
                "feedback": f"応答のパースに失敗: {str(e)}"
            }
