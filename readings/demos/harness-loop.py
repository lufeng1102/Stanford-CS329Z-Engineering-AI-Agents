#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Harness 调用 Tool 的原理 —— 一个不用框架、只用 chat completion 的最小实现
======================================================================

配套：deepseek-toolcall.py 讲的是「工具调用怎么从模型里出来」（模型侧）。
      本文件讲另一半：「harness 怎么把工具调用接起来」（harness 侧）。

核心主张：**整个循环里没有一处需要模型来「指导」。循环是代码写的。**

用法
----
    python3 harness-loop.py                    # 默认用假模型跑，零网络 —— 证明循环是纯 harness 代码
    python3 harness-loop.py --model live       # 换真模型，同一条循环，一行代码不用改
    python3 harness-loop.py --scenario loop    # 看刹车：模型死循环时 harness 怎么停
    python3 harness-loop.py --break-api        # 故意写错，看 API 报什么（需 --model live）

依赖：纯标准库。凭证：--model live 从环境读 ANTHROPIC_BASE_URL / ANTHROPIC_AUTH_TOKEN，只打印变量名。
"""

import argparse
import ast
import json
import os
import re
import sys

MAX_RESULT_CHARS = 600          # 单条工具结果回灌给模型的上限
MAX_STEPS = 8                   # 硬刹车：最多几轮
REPEAT_LIMIT = 2                # 连续 N 次「同样的调用」就停


def rule(t):
    print("\n" + "=" * 78 + f"\n  {t}\n" + "=" * 78)


def sub(t):
    print(f"\n  ── {t} " + "─" * max(0, 66 - len(t)))


# ==========================================================================
# 1. 工具注册表 —— 一处定义三样东西：schema、实现、危险等级
# ==========================================================================

def _calculator(expression):
    """白名单 AST 求值。绝不 eval。"""
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
               ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.USub, ast.UAdd, ast.FloorDiv)
    tree = ast.parse(expression, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError(f"不接受的语法: {type(node).__name__}")
    return {"expression": expression, "value": eval(compile(tree, "<calc>", "eval"), {"__builtins__": {}})}


_WEATHER = {"北京": {"temp_c": 23, "sky": "晴", "wind": "西北风 3 级"},
            "上海": {"temp_c": 26, "sky": "多云", "wind": "东风 2 级"}}


def _get_weather(city):
    if city not in _WEATHER:
        # 注意：这不是抛异常给 harness 崩，而是**把错误当成一种结果**
        raise LookupError(f"没有 {city} 的数据，已知城市：{list(_WEATHER)}")
    return {"city": city, **_WEATHER[city]}


_NOTES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          os.pardir, "notes")


def _search_notes(query, limit=5):
    """真去读本地笔记 —— 这个工具会返回很长的结果，用来看截断。"""
    hits = []
    d = os.path.normpath(_NOTES_DIR)
    if os.path.isdir(d):
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".md"):
                continue
            path = os.path.join(d, fn)
            try:
                text = open(path, encoding="utf-8").read()
            except OSError:
                continue
            for i, line in enumerate(text.splitlines(), 1):
                if query.lower() in line.lower():
                    hits.append({"file": fn, "line": i, "text": line.strip()[:160]})
                    if len(hits) >= limit:
                        break
            if len(hits) >= limit:
                break
    return {"query": query, "n_hits": len(hits), "hits": hits}


TOOLS = {
    "calculator": {
        "fn": _calculator,
        "danger": "safe",                    # 只读、无副作用 → 不用问
        "schema": {"name": "calculator",
                   "description": "计算一个算术表达式，支持 + - * / ** % 和括号。",
                   "input_schema": {"type": "object",
                                    "properties": {"expression": {"type": "string",
                                                                  "description": "如 (23*4+7)/3"}},
                                    "required": ["expression"]}},
    },
    "get_weather": {
        "fn": _get_weather,
        "danger": "safe",
        "schema": {"name": "get_weather",
                   "description": "查询某个城市的实时天气。",
                   "input_schema": {"type": "object",
                                    "properties": {"city": {"type": "string"}},
                                    "required": ["city"]}},
    },
    "search_notes": {
        "fn": _search_notes,
        "danger": "safe",
        "schema": {"name": "search_notes",
                   "description": "在本课程的 Markdown 笔记里做全文检索。",
                   "input_schema": {"type": "object",
                                    "properties": {"query": {"type": "string"}},
                                    "required": ["query"]}},
    },
    "delete_file": {                          # 故意放一个危险工具，演示权限闸门
        "fn": lambda path: {"deleted": path},
        "danger": "write",
        "schema": {"name": "delete_file",
                   "description": "删除一个文件。",
                   "input_schema": {"type": "object",
                                    "properties": {"path": {"type": "string"}},
                                    "required": ["path"]}},
    },
}


def tools_for_api():
    """★ 原理 1：registry → API 的 tools 数组。schema 是从注册表**生成**的，不是手抄的。"""
    return [t["schema"] for t in TOOLS.values()]


# ==========================================================================
# 2. 执行器 —— 权限 → 校验 → 执行 → 截断，四步全都是确定性代码
# ==========================================================================

APPROVED = set()          # 离线时的「人类批准」记录；真实 harness 这里是弹窗


def ask_human(name, args):
    """权限闸门。真 harness 会弹窗；这里用策略函数代替，保持可离线跑。"""
    if TOOLS[name]["danger"] == "safe":
        return True
    if name in APPROVED:
        return True
    print(f"      [闸门] {name}{args} 需要批准 —— 无人应答，拒绝")
    return False


def execute(block):
    """把**一个** tool_use 块变成**一个** tool_result 块。

    这就是 harness 的核心职责。注意这里返回的是「结果块」，不是「结果」——
    因为 API 要的就是块，而且**失败也必须变成一个块**。
    """
    name, args, tuid = block["name"], block["input"], block["id"]

    if name not in TOOLS:
        return {"type": "tool_result", "tool_use_id": tuid, "is_error": True,
                "content": f"unknown tool: {name}"}

    required = TOOLS[name]["schema"]["input_schema"].get("required", [])
    missing = [k for k in required if k not in args]
    if missing:
        return {"type": "tool_result", "tool_use_id": tuid, "is_error": True,
                "content": f"missing required args: {missing}"}

    if not ask_human(name, args):
        return {"type": "tool_result", "tool_use_id": tuid, "is_error": True,
                "content": "permission denied by user"}

    try:
        out = TOOLS[name]["fn"](**args)
        is_err = False
    except Exception as e:                     # ★ 原理 2：异常不外抛，转成结果回灌
        out, is_err = f"{type(e).__name__}: {e}", True

    text = out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)
    if len(text) > MAX_RESULT_CHARS:           # ★ 原理 3：截断，别让一个结果吃掉窗口
        text = text[:MAX_RESULT_CHARS] + f"…[truncated, 原长 {len(text)}]"
    r = {"type": "tool_result", "tool_use_id": tuid, "content": text}
    if is_err:
        r["is_error"] = True
    return r


# ==========================================================================
# 3. 两个模型实现 —— 同一个接口，证明循环不依赖模型是谁
# ==========================================================================

class FakeModel:
    """脚本化的假模型。用来证明：**这一整条循环没有模型也跑得起来。**"""

    def __init__(self, script):
        self.script = list(script)
        self.n = 0

    def __call__(self, messages):
        self.n += 1
        i = min(self.n - 1, len(self.script) - 1)
        return self.script[i](self.n)


_TU_SEQ = [0]


def _tu(_n, name, args):
    """生成一个 tool_use 块。**id 必须全局唯一** —— 同轮的两个调用也不能重号（原理 7）。"""
    _TU_SEQ[0] += 1
    return {"type": "tool_use", "id": f"call_{_TU_SEQ[0]:02d}", "name": name, "input": args}


NORMAL_SCRIPT = [
    # 第 1 轮：一次吐两个 tool_use（并行调用）
    lambda n: {"stop_reason": "tool_use", "content": [
        {"type": "text", "text": "先算一下再查天气。"},
        _tu(n, "calculator", {"expression": "(23*4+7)/3"}),
        _tu(n, "get_weather", {"city": "北京"}),
    ]},
    # 第 2 轮：查一个不存在的城市 —— 看错误怎么回灌、模型怎么改
    lambda n: {"stop_reason": "tool_use", "content": [
        _tu(n, "get_weather", {"city": "火星"}),
        _tu(n, "search_notes", {"query": "toolken"}),
    ]},
    # 第 3 轮：收口
    lambda n: {"stop_reason": "end_turn", "content": [
        {"type": "text", "text": "算出来是 33；北京 23°C 晴。火星没有数据。"},
    ]},
]

LOOP_SCRIPT = [   # 同一个调用反复发，看刹车
    lambda n: {"stop_reason": "tool_use", "content": [_tu(n, "get_weather", {"city": "北京"})]},
]


class ApiError(Exception):
    """带原文的 API 错误 —— 错误信息本身就是最好的教材。"""

    def __init__(self, status, body):
        super().__init__(f"HTTP {status}")
        self.status, self.body = status, body


class LiveModel:
    """真模型。注意它和 FakeModel 的**接口完全一样** —— 循环不知道自己在跟谁说话。"""

    def __init__(self, model):
        import httpx
        self.model = model
        self.base = os.environ["ANTHROPIC_BASE_URL"].rstrip("/")
        self.h = {"x-api-key": os.environ["ANTHROPIC_AUTH_TOKEN"],
                  "anthropic-version": "2023-06-01", "content-type": "application/json"}
        self.httpx = httpx

    def __call__(self, messages):
        body = {"model": self.model, "max_tokens": 1024,
                "tools": tools_for_api(), "messages": messages}
        r = self.httpx.post(self.base + "/v1/messages", headers=self.h, json=body, timeout=180)
        if r.status_code != 200:
            raise ApiError(r.status_code, r.text)
        d = r.json()
        return {"stop_reason": d["stop_reason"], "content": d["content"],
                "usage": d.get("usage")}


# ==========================================================================
# 4. 循环本体 —— 这就是 harness
# ==========================================================================

class Harness:
    def __init__(self, model, verbose=True):
        self.model = model
        self.history = []            # ★ 原理 4：状态的主人在这里，不在 API
        self.verbose = verbose
        self.trace = []

    def log(self, *a):
        if self.verbose:
            print("   ", *a)

    def run(self, user_text):
        self.history.append({"role": "user", "content": user_text})
        seen = []
        step = 0

        while True:
            step += 1
            sub(f"step {step} · 发出 {len(self.history)} 条消息（API 无状态，全史重发）")

            resp = self.model(self.history)
            content, stop = resp["content"], resp["stop_reason"]
            self.log(f"stop_reason = {stop!r}")
            for b in content:
                if b["type"] == "text":
                    self.log(f"text     : {b['text'][:100]}")
                elif b["type"] == "tool_use":
                    self.log(f"tool_use : {b['name']}({b['input']})  id={b['id']}")

            # ★ 原理 5：先把 assistant turn 原样存进历史 —— 少存这一条，下一轮 API 直接 400
            self.history.append({"role": "assistant", "content": content})

            # ★ 原理 6：退出判据是 stop_reason，不是「模型说了什么」
            if stop != "tool_use":
                self.log(f"→ stop_reason != tool_use，收口")
                break

            # ---- 刹车 1：硬步数 ----
            if step >= MAX_STEPS:
                self.log(f"→ 撞到 MAX_STEPS={MAX_STEPS}，强制停")
                break

            # ---- 执行本轮的**全部** tool_use，一个 user turn 回全部结果 ----
            blocks = [b for b in content if b["type"] == "tool_use"]
            results = []
            for b in blocks:
                key = (b["name"], json.dumps(b["input"], sort_keys=True, ensure_ascii=False))
                seen.append(key)
                results.append(execute(b))
                self.log(f"   ↳ {b['name']} → {(results[-1]['content'])[:90]}"
                         f"{'  [ERROR]' if results[-1].get('is_error') else ''}")

            # ---- 刹车 2：同一次调用重复太多次 ----
            if seen.count(seen[-1]) > REPEAT_LIMIT:
                self.log(f"→ 同一个调用重复了 {seen.count(seen[-1])} 次，判定死循环，停")
                break

            # ★ 原理 7：一个 user turn，里面装齐本轮所有 tool_result，id 一一对上
            self.history.append({"role": "user", "content": results})
            self.log(f"→ 回灌 {len(results)} 个 tool_result")

        sub("退出")
        self.log(f"共 {step} 步，历史里 {len(self.history)} 条消息")
        return self.history[-1]["content"] if self.history else []


# ==========================================================================
# 5. 演示
# ==========================================================================

def show_invariants():
    rule("原理清单 —— 这七条就是「harness 调用 tool」的全部")
    items = [
        ("1  schema 从注册表生成", "tools=[...] 是序列化的产物，不是手抄的。加工具只改注册表。"),
        ("2  异常转成结果",        "工具抛错不外抛，包成 is_error 的 tool_result 回灌，模型才改得了。"),
        ("3  结果必须截断",        "一个搜索结果就能吃掉整个窗口。截断发生在 harness，不在模型。"),
        ("4  状态的主人是 harness", "API 完全无状态，每轮把整个 history 重发。删掉一条就少一条。"),
        ("5  先存 assistant turn",  "含 tool_use 的那条必须先入史，否则下一轮 API 400。"),
        ("6  退出看 stop_reason",   "不是看模型说了什么，是看结构化字段。这是循环的第一性判据。"),
        ("7  id 配对 + 同轮同 turn", "tool_result 的 tool_use_id 要对上，且本轮的必须装在同一个 user turn 里。"),
    ]
    for a, b in items:
        print(f"  {a:<26} {b}")
    print()
    print("  ★ 七条里**没有一条**需要模型来「指导」。整个循环是代码写的 ——")
    print("    这正是 HW1 要求「不用框架、只用 chat completion」的意思。")
    print("    也回答了那个问题：harness 里没有 Gorilla 的位置，因为那个位置是 while 循环。")


def break_api(model):
    """故意写错，看 API 到底报什么。这是最快理解约束的办法。"""
    rule("对照实验 —— 故意违反上面第 5 / 第 7 条，看 API 报什么")
    if model is None:
        print("  需要 --model live")
        return
    base_msgs = [{"role": "user", "content": "北京天气？"}]
    r = model(base_msgs)
    tu = [b for b in r["content"] if b["type"] == "tool_use"]
    if not tu:
        print("  模型没吐 tool_use，跳过")
        return
    good = {"type": "tool_result", "tool_use_id": tu[0]["id"], "content": "23C"}
    cases = [
        ("正常（七条都遵守）",
         base_msgs + [{"role": "assistant", "content": r["content"]},
                      {"role": "user", "content": [good]}]),
        ("漏存 assistant turn（违反 5）",
         base_msgs + [{"role": "user", "content": [good]}]),
        ("tool_use_id 对不上（违反 7）",
         base_msgs + [{"role": "assistant", "content": r["content"]},
                      {"role": "user", "content": [{**good, "tool_use_id": "call_bogus"}]}]),
    ]
    for label, msgs in cases:
        try:
            out = model(msgs)
            print(f"\n  {label:<32} → OK  stop_reason={out['stop_reason']}")
        except ApiError as e:
            msg = e.body
            try:
                msg = json.loads(e.body)["error"]["message"]
            except Exception:
                pass
            print(f"\n  {label:<32} → API {e.status}")
            print(f"      {msg[:260]}")
    print("\n  ★ 看第一句就知道：**Each `tool_result` block must have a corresponding")
    print("    `tool_use` block in the previous message.** —— API 在替你把原理 5 和 7 兜底。")
    print("    harness 写错，模型再强也救不回来。")


def main():
    ap = argparse.ArgumentParser(description="Harness 调用 Tool 的最小实现")
    ap.add_argument("--model", choices=["fake", "live"], default="fake")
    ap.add_argument("--scenario", choices=["normal", "loop"], default="normal")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--break-api", action="store_true")
    args = ap.parse_args()

    rule("Harness 调用 Tool 的原理")
    print(f"  模型: {args.model}   场景: {args.scenario}")
    print(f"  注册表里有 {len(TOOLS)} 个工具: {list(TOOLS)}")
    print(f"  刹车: MAX_STEPS={MAX_STEPS}  REPEAT_LIMIT={REPEAT_LIMIT}  "
          f"MAX_RESULT_CHARS={MAX_RESULT_CHARS}")

    sub("发给 API 的 tools 数组（从注册表生成）")
    print("    " + json.dumps(tools_for_api()[0], ensure_ascii=False)[:200] + " …")

    if args.model == "live":
        model = LiveModel(os.environ.get("ANTHROPIC_MODEL", "deepseek-chat"))
        print(f"    凭证来源: 环境变量 ANTHROPIC_AUTH_TOKEN（值不打印）")
    else:
        model = FakeModel(NORMAL_SCRIPT if args.scenario == "normal" else LOOP_SCRIPT)
        print("    假模型：脚本化响应，零网络。循环照跑 —— 这就是要证明的事。")

    prompt = ("帮我算一下 (23*4+7)/3 等于多少，再看看北京天气，"
              "顺便在笔记里搜一下 toolken。")
    h = Harness(model, verbose=not args.quiet)
    final = h.run(prompt)

    sub("最终回答")
    for b in final:
        if b.get("type") == "text":
            print("  " + b["text"])

    show_invariants()
    if args.break_api:
        break_api(LiveModel(os.environ.get("ANTHROPIC_MODEL", "deepseek-chat"))
                  if args.model == "live" else None)

if __name__ == "__main__":
    main()
