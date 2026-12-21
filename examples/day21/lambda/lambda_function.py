# スタッフの連絡先（練習用の架空のデータ）
CONTACTS = {
    "Aさん": "090-0000-1111",
    "Bさん": "090-0000-2222",
    "山田さん": "090-0000-9999",
}


def lambda_handler(event, context):
    # Gateway から呼ばれると「ターゲット名___ツール名」が入ってくる
    tool = context.client_context.custom["bedrockAgentCoreToolName"].split("___")[-1]

    if tool == "get_staff_contact":
        name = event.get("name", "")
        phone = CONTACTS.get(name)
        if phone is None:
            return {"error": f"{name} の連絡先は見つかりませんでした", "staff": list(CONTACTS)}
        return {"name": name, "phone": phone}

    return {"error": f"知らないツールです: {tool}"}
