"""定義で切り替える版の Make シナリオの設計図を作る。

    py -I build_forms_blueprint.py  →  forms_blueprint.json

WOFF 1 つ・シナリオ 1 本で、フォームの中身はデータストア「woff_forms」の定義 (key = フォーム ID) で切り替える。
  1 Custom webhook (HTTP メソッドを受け取る)
  2 Router
     ① GET (mode なし)      → 3 Webhook response: forms.html (どのフォームでも同じ HTML)
     ② GET (mode=def)       → 4 Data store 取得 (key = form) → 5 Webhook response: 定義の JSON
     ③ POST                 → 6 Data store 取得 (key = form) → 7 HTTP: その定義の boardId に投稿 → 8 Webhook response
フォームを足すときは、データストアに 1 件足すだけ (シナリオも WOFF も増やさない)。
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
HOOK_ID = 0          # 自分の Webhook の番号 (シナリオを Export blueprint すると "hook": の値で分かる)
DATASTORE_ID = 0     # 自分のデータストアの番号 (データストアを開いた URL の末尾)

html = (HERE / "forms.html").read_text(encoding="utf-8")
assert "{{" not in html, "HTML に {{ があると Make の差し込みと解釈される"

method = "{{1.`__IMTMETHOD__`}}"


def respond(mid, x, y, body, ctype):
    return {
        "id": mid, "module": "gateway:WebhookRespond", "version": 1, "parameters": {},
        "mapper": {"status": "200", "body": body, "headers": [{"key": "Content-Type", "value": ctype},
                                                                   {"key": "Cache-Control", "value": "no-store"}]},
        "metadata": {"designer": {"x": x, "y": y}},
    }


def get_record(mid, x, y, flt=None):
    m = {
        "id": mid, "module": "datastore:GetRecord", "version": 1,
        "parameters": {"datastore": DATASTORE_ID},
        "mapper": {"key": "{{1.form}}", "returnWrapped": False},
        "metadata": {"designer": {"x": x, "y": y}},
    }
    if flt:
        m["filter"] = flt
    return m


page = respond(3, 600, -300, html, "text/html; charset=utf-8")
page["filter"] = {"name": "画面 (GET)", "conditions": [[
    {"a": method, "b": "GET", "o": "text:equal:ci"},
    {"a": "{{1.mode}}", "o": "notexist"},
]]}

route_def = [
    get_record(4, 600, 0, {"name": "定義 (GET mode=def)", "conditions": [[
        {"a": method, "b": "GET", "o": "text:equal:ci"},
        {"a": "{{1.mode}}", "b": "def", "o": "text:equal"},
    ]]}),
    respond(5, 900, 0, "{{4.def}}", "application/json; charset=utf-8"),
]

route_post = [
    get_record(6, 600, 300, {"name": "送信 (POST)", "conditions": [[
        {"a": method, "b": "POST", "o": "text:equal:ci"},
    ]]}),
    {
        "id": 7, "module": "http:ActionSendData", "version": 3,
        "parameters": {"handleErrors": True, "useNewZLibDeCompress": True},
        "mapper": {
            "url": "https://www.worksapis.com/v1.0/boards/{{6.boardId}}/posts",
            "method": "post",
            "headers": [{"name": "Authorization", "value": "Bearer {{1.token}}"}],
            "qs": [], "bodyType": "raw", "contentType": "application/json",
            "parseResponse": True, "serializeUrl": False, "shareCookies": False,
            "rejectUnauthorized": True, "followRedirect": True, "useQuerystring": False,
            "gzip": True, "useMtls": False, "followAllRedirects": False,
            "data": "{{1.post}}",
        },
        "metadata": {"designer": {"x": 900, "y": 300}},
    },
    respond(8, 1200, 300, '{"ok": true, "statusCode": {{7.statusCode}}}', "application/json"),
]

blueprint = {
    "name": "WOFF フォーム (定義で切り替え)",
    "flow": [
        {"id": 1, "module": "gateway:CustomWebHook", "version": 1,
         "parameters": {"hook": HOOK_ID, "maxResults": 1}, "mapper": {},
         "metadata": {"designer": {"x": 0, "y": 0}}},
        {"id": 2, "module": "builtin:BasicRouter", "version": 1, "mapper": None,
         "metadata": {"designer": {"x": 300, "y": 0}},
         "routes": [{"flow": [page]}, {"flow": route_def}, {"flow": route_post}]},
    ],
    "metadata": {
        "instant": True, "version": 1,
        "scenario": {"roundtrips": 1, "maxErrors": 3, "autoCommit": True, "autoCommitTriggerLast": True,
                     "sequential": False, "confidential": True, "dataloss": False, "dlq": False,
                     "freshVariables": False},
        "designer": {"orphans": []},
    },
}

(HERE / "forms_blueprint.json").write_text(json.dumps(blueprint, ensure_ascii=False, indent=2), encoding="utf-8")
print("forms_blueprint.json", len(html), "chars of HTML")
