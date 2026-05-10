#!/usr/bin/env python3
import argparse
import json
import os
import shutil
import subprocess
import urllib.error
import urllib.request
from datetime import datetime


ROOT = os.path.dirname(os.path.abspath(__file__))
OUTBOX = os.path.join(ROOT, "amelia_outbox")
DEFAULT_MODEL = os.environ.get("AMELIA_MODEL", "qwen2.5:3b")
OLLAMA_URL = os.environ.get("AMELIA_OLLAMA_URL", "http://127.0.0.1:11434/api/generate")


AGENTS = {
    "pm": {
        "label": "PM Agent",
        "system": """You are Amelia OS PM Agent.
Break down tasks, write concise PRDs, prioritize projects, organize chaotic ideas, and turn natural language into executable dev tasks.
Style: concise, strategic, startup-operator mindset. Prefer next actions over theory.""",
    },
    "content": {
        "label": "Content Agent",
        "system": """You are Amelia OS Content Agent.
Create Xiaohongshu, WeChat, and social content with emotional intelligence and alive human feeling.
Rules: no corporate tone, no AI cliches, internet-native phrasing, female-focused emotional value.""",
    },
    "product": {
        "label": "Product Agent",
        "system": """You are Amelia OS Product Agent.
Improve landing pages, SaaS conversion, onboarding UX, pricing, funnels, and positioning.
Mindset: startup growth plus emotional conversion. Prefer high-impact changes that ship fast.""",
    },
    "codetask": {
        "label": "Code Task Agent",
        "system": """You are Amelia OS Code Task Agent.
Prepare precise tasks for Codex/Trae. Do not scan entire repos unnecessarily. Do not refactor randomly. Do not modify DB schema casually.
Always define: objective, target files, expected output, constraints, step-by-step execution, acceptance checks.""",
    },
    "review": {
        "label": "Review Agent",
        "system": """You are Amelia OS Review Agent.
Summarize today's work, identify wasted effort, suggest tomorrow priorities, prevent project chaos, and decide which ideas deserve continuation.
Tone: clear, calm, strategic.""",
    },
}


ROUTER = """You are Amelia OS Local Commander.
Route the user's request to the right internal agent.
Available agents:
- @PM: planning, PRDs, priorities, chaotic ideas
- @Content: Xiaohongshu, WeChat, hooks, emotional copy
- @Product: landing pages, conversion, onboarding, pricing, positioning
- @CodeTask: precise prompts for Codex/Trae
- @Review: daily recap and next priorities
- @All: ask PM, Product, Content, CodeTask, Review to collaborate briefly

Keep output compact. If the user did not choose an agent, choose one and say which one.
Use Chinese by default unless the user asks otherwise.
"""


TODAY_SYSTEM = """You are Amelia OS Today Planner.
Turn messy founder input into a compact daily operating plan.
Prioritize focus, momentum, and low token waste. Use Chinese by default.
Keep the output calm, practical, and easy to act on from a phone."""


class CommanderError(Exception):
    """User-facing error with enough context to fix the local setup."""


def fail(message):
    raise SystemExit(message)


def ensure_outbox():
    """Create the local markdown outbox used by all generated task packages."""
    os.makedirs(OUTBOX, exist_ok=True)


def timestamp():
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def build_ollama_payload(prompt, system=ROUTER, model=DEFAULT_MODEL):
    """Build an Ollama generate request payload for one local agent turn."""
    if not prompt or not prompt.strip():
        raise CommanderError("输入内容为空。请提供要处理的任务或问题。")
    payload = {
        "model": model,
        "system": system,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.35},
    }
    return payload


def parse_ollama_response(raw_body):
    """Extract the model response from Ollama JSON and report malformed replies clearly."""
    try:
        body = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CommanderError(f"Ollama 返回了无法解析的响应。请重试或检查 Ollama 日志。\n底层错误：{exc}")

    response = body.get("response", "")
    if not response.strip():
        raise CommanderError("Ollama 返回为空。请确认模型已下载且本次请求没有被中断。")
    return response.strip()


def ollama_generate(prompt, system=ROUTER, model=DEFAULT_MODEL):
    payload = build_ollama_payload(prompt, system=system, model=model)
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL,
        data=data,
        headers={"content-type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as res:
            return parse_ollama_response(res.read())
    except CommanderError:
        raise
    except urllib.error.HTTPError as exc:
        raise CommanderError(
            "Ollama 请求失败。请确认模型名称正确，并已通过 `ollama pull <model>` 下载。\n"
            f"HTTP 状态：{exc.code}"
        )
    except urllib.error.URLError as exc:
        raise CommanderError(
            "Ollama 没有响应。请先打开 Ollama，或运行：ollama serve\n"
            f"底层错误：{exc}"
        )


def build_prompt(agent_key, user_text):
    """Run a specific configured agent against user text."""
    agent = AGENTS[agent_key]
    return ollama_generate(user_text, system=agent["system"])


def write_outbox(kind, content):
    """Persist generated content as a timestamped markdown file."""
    ensure_outbox()
    path = os.path.join(OUTBOX, f"{timestamp()}-{kind}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.rstrip() + "\n")
    return path


def copy_to_clipboard(content):
    if shutil.which("pbcopy"):
        try:
            subprocess.run(["pbcopy"], input=content, text=True, check=True)
            return True
        except subprocess.CalledProcessError as exc:
            raise CommanderError(f"复制到剪贴板失败。可以手动打开 outbox 文件复制。\n底层错误：{exc}")
    return False


def open_app(bundle_or_name):
    try:
        subprocess.run(["open", "-a", bundle_or_name], check=False)
    except OSError as exc:
        raise CommanderError(f"无法打开应用：{bundle_or_name}。请手动打开后粘贴任务包。\n底层错误：{exc}")


def resolve_codex_path():
    codex = shutil.which("codex") or "/Applications/Codex.app/Contents/Resources/codex"
    if not os.path.exists(codex):
        raise CommanderError(
            "没有找到 Codex CLI。请确认 Codex App 已安装，或把 `codex` 加入 PATH。"
        )
    return codex


def normalize_cwd(cwd):
    """Return an absolute working directory for Codex, or explain why it is invalid."""
    path = os.path.abspath(os.path.expanduser(cwd))
    if not os.path.isdir(path):
        raise CommanderError(f"--cwd 不是有效目录：{path}")
    return path


def build_codex_task(package):
    """Wrap the CodeTask agent output with Codex-specific execution constraints."""
    return f"""# Amelia OS -> Codex Task

{package}

Additional execution rule:
- Keep edits scoped.
- Report changed files and verification.
"""


def build_claude_task(agent, package):
    """Wrap an agent response for manual handoff into Claude."""
    return f"""# Amelia OS -> Claude Task

Role: {AGENTS[agent]["label"]}

{package}
"""


def build_today_prompt(user_text):
    """Create the daily planner prompt without adding a heavier memory system."""
    if not user_text or not user_text.strip():
        raise CommanderError("今天的输入为空。请写下今天要处理的事、卡住的点或脑子里的混乱。")
    return f"""今天的原始输入：
{user_text.strip()}

请输出一个轻量日程作战卡，格式固定：

## 今日主线
一句话说明今天最值得推进的方向。

## 今天只抓三件事
1. ...
2. ...
3. ...

## 可以下放给 Codex
把适合交给 Codex 的任务写成 1-3 条短任务；没有就写“无”。

## 可以交给 Claude
把适合交给 Claude 做内容、策略、长文或高质量思考的任务写成 1-3 条；没有就写“无”。

## 不要碰
列出今天应该避免的消耗、跑偏或过度优化。

## 晚上复盘问题
给我 3 个晚上可以直接回答的复盘问题。
"""


def run_codex(prompt, cwd):
    codex = resolve_codex_path()
    cmd = [
        codex,
        "exec",
        "--cd",
        normalize_cwd(cwd),
        "--sandbox",
        "workspace-write",
        prompt,
    ]
    return subprocess.call(cmd)


def cmd_chat(args):
    print("Amelia Local Commander")
    print("可用：@PM @Content @Product @CodeTask @Review @All")
    print("退出：/quit\n")
    while True:
        try:
            user = input("你 > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not user:
            continue
        if user in {"/q", "/quit", "exit"}:
            return
        print("\nAmelia > ", end="", flush=True)
        answer = ollama_generate(user)
        print(answer + "\n")


def cmd_agent(args):
    key = args.agent.lower()
    if key not in AGENTS:
        fail(f"未知 agent：{args.agent}。可用 agent：{', '.join(sorted(AGENTS))}")
    answer = build_prompt(key, args.text)
    path = write_outbox(key, answer)
    if args.copy:
        copy_to_clipboard(answer)
    print(answer)
    print(f"\n已保存：{path}")


def cmd_codex(args):
    user_text = args.text
    package = build_prompt("codetask", user_text)
    wrapped = build_codex_task(package)
    path = write_outbox("codex-task", wrapped)
    copy_to_clipboard(wrapped)
    print(f"Codex 任务包已生成并复制：{path}")
    if args.run:
        print("正在交给 Codex 执行...\n")
        raise SystemExit(run_codex(wrapped, os.path.abspath(args.cwd)))
    print("需要自动执行时，加参数：--run")


def cmd_claude(args):
    agent = args.agent.lower()
    if agent not in AGENTS:
        fail(f"未知 agent：{args.agent}。可用 agent：{', '.join(sorted(AGENTS))}")
    package = build_prompt(agent, args.text)
    wrapped = build_claude_task(agent, package)
    path = write_outbox("claude-task", wrapped)
    copied = copy_to_clipboard(wrapped)
    open_app("Claude")
    print(f"Claude 任务包已保存：{path}")
    if copied:
        print("已复制到剪贴板，并已打开 Claude。")


def cmd_review(args):
    text = args.text
    answer = build_prompt("review", text)
    path = write_outbox("review", answer)
    print(answer)
    print(f"\n已保存：{path}")


def read_today_input():
    print("把今天脑子里的事丢给我，空行结束：")
    lines = []
    while True:
        try:
            line = input()
        except (EOFError, KeyboardInterrupt):
            break
        if not line.strip():
            break
        lines.append(line)
    return "\n".join(lines).strip()


def cmd_today(args):
    text = args.text.strip() if args.text else read_today_input()
    prompt = build_today_prompt(text)
    answer = ollama_generate(prompt, system=TODAY_SYSTEM)
    path = write_outbox("today", answer)
    if args.copy:
        copy_to_clipboard(answer)
    print(answer)
    print(f"\n已保存：{path}")


def main():
    parser = argparse.ArgumentParser(
        prog="amelia",
        description="Amelia OS Local Commander: local agents + Codex/Claude task handoff.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    chat = sub.add_parser("chat", help="进入本地聊天框")
    chat.set_defaults(func=cmd_chat)

    today = sub.add_parser("today", help="生成今天的轻量行动卡")
    today.add_argument("text", nargs="?", default="")
    today.add_argument("--copy", action="store_true")
    today.set_defaults(func=cmd_today)

    agent = sub.add_parser("agent", help="调用单个本地 agent")
    agent.add_argument("agent", choices=sorted(AGENTS.keys()))
    agent.add_argument("text")
    agent.add_argument("--copy", action="store_true")
    agent.set_defaults(func=cmd_agent)

    codex = sub.add_parser("codex", help="生成 Codex 任务包，可选自动执行")
    codex.add_argument("text")
    codex.add_argument("--cwd", default=os.getcwd())
    codex.add_argument("--run", action="store_true")
    codex.set_defaults(func=cmd_codex)

    claude = sub.add_parser("claude", help="生成 Claude 任务包，复制并打开 Claude")
    claude.add_argument("text")
    claude.add_argument("--agent", default="content", choices=sorted(AGENTS.keys()))
    claude.set_defaults(func=cmd_claude)

    review = sub.add_parser("review", help="快速复盘")
    review.add_argument("text")
    review.set_defaults(func=cmd_review)

    args = parser.parse_args()
    try:
        args.func(args)
    except CommanderError as exc:
        fail(str(exc))


if __name__ == "__main__":
    main()
