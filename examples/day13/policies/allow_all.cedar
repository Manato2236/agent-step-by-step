// Gateway のすべてのツールを使えるようにする（ポリシーエンジンは、許可したものしか通さないため）
permit (
    principal,
    action,
    resource == AgentCore::Gateway::"<Gateway の ARN>"
);
