#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DeepSeek 工具调用解剖 —— 一个可执行的例子
=========================================

回答 L4 p48 那个问题：DeepSeek 这一代说的
「一个模型 + 一套 chat template + 一个 API 格式」
落地到底长什么样？harness 里到底有没有第二个模型在指导工具调用？

用法
----
    python3 deepseek-toolcall.py                     # 离线（用 2026-10-08 的实测抓取）
    python3 deepseek-toolcall.py --live              # 真打 API
    python3 deepseek-toolcall.py --tokenizer F.json  # 用真 tokenizer.json 重算 Layer 1
    python3 deepseek-toolcall.py --fetch-tokenizer   # 先下官方 tokenizer.json（7.8MB）

依赖：Layer 1/2/4/5 零依赖；--live 用 httpx；--tokenizer 用 tokenizers。
凭证：--live 从环境读 ANTHROPIC_BASE_URL + ANTHROPIC_AUTH_TOKEN，本脚本只打印变量名，不打印值。
来源：token 表与 chat template 取自 huggingface.co/deepseek-ai/DeepSeek-V3.1（2026-10-08 抓）。
"""

import argparse
import json
import os
import sys
import unicodedata

# --------------------------------------------------------------------------
# 常量：官方 tokenizer.json / tokenizer_config.json 里抄出来的真值
# --------------------------------------------------------------------------

# 全角竖线 U+FF5C 和下划线 U+2581 —— 这两个字符是承重的，不是装饰
FW_BAR = "｜"   # ｜
FW_USC = "▁"   # ▁

# 官方 added_tokens 里的工具族 token（id 与 special 标志都是真值）
TOOL_TOKENS = {
    "<｜tool▁calls▁begin｜>":  {"id": 128806, "special": False},
    "<｜tool▁calls▁end｜>":    {"id": 128807, "special": False},
    "<｜tool▁call▁begin｜>":   {"id": 128808, "special": False},
    "<｜tool▁call▁end｜>":     {"id": 128809, "special": False},
    "<｜tool▁outputs▁begin｜>": {"id": 128810, "special": False},
    "<｜tool▁outputs▁end｜>":   {"id": 128811, "special": False},
    "<｜tool▁output▁begin｜>": {"id": 128812, "special": False},
    "<｜tool▁output▁end｜>":   {"id": 128813, "special": False},
    "<｜tool▁sep｜>":         {"id": 128814, "special": False},
    "<｜User｜>":             {"id": 128803, "special": False},
    "<｜Assistant｜>":        {"id": 128804, "special": False},
    "<think>":                {"id": 128798, "special": False},
    "</think>":               {"id": 128799, "special": False},
    "<|EOT|>":                {"id": 128805, "special": True},
    "<｜begin▁of▁sentence｜>": {"id": 0,      "special": True},
    "<｜end▁of▁sentence｜>":   {"id": 1,      "special": True},
    "<｜▁pad▁｜>":             {"id": 2,      "special": True},
}
BOS = "<｜begin▁of▁sentence｜>"
EOS = "<｜end▁of▁sentence｜>"

# 2026-10-08 用官方 tokenizer.json（128815 词表）实测的编码结果
FIXTURE_ENCODE = {
    "real": {
        "text": '<｜tool▁calls▁begin｜>get_weather<｜tool▁sep｜>{"city": "北京"}<｜tool▁call▁end｜>',
        "ids": [128806, 1133, 65, 50219, 128814, 24313, 37399, 3362, 582, 6127, 62773, 128809],
        "toks": ["<｜tool▁calls▁begin｜>", "get", "_", "weather", "<｜tool▁sep｜>",
                 '{"', "city", '":', 'Ġ"', "北京", '"}', "<｜tool▁call▁end｜>"],
    },
    "fake": {
        "text": '<|tool_calls_begin|>get_weather<|tool_sep|>{"city": "北京"}<|tool_call_end|>',
        "ids": [30, 94, 72461, 4941, 12548, 65, 8277, 94, 32, 1133, 65, 50219, 30, 94, 72461,
                30523, 82, 94, 32, 24313, 37399, 3362, 582, 6127, 62773, 30, 94, 72461,
                112042, 42616, 94, 32],
        "toks": ["<", "|", "tool", "_c", "alls", "_", "begin", "|", ">", "get", "_", "weather",
                 "<", "|", "tool", "_se", "p", "|", ">", '{"', "city", '":', 'Ġ"', "北京", '"}',
                 "<", "|", "tool", "_call", "_end", "|", ">"],
    },
}

# 2026-10-08 通过中转端点实测抓到的一轮完整往返（下文 --live 会重跑一遍）
FIXTURE_LIVE = {
    "requested_model": "deepseek-v4-pro",
    "reported_model": "deepseek-flash",
    "endpoint_host": "https://apifusion.aispeech.com.cn",
    "tools_declared": {                       # 出口 A：声明 tools
        "stop_reason": "tool_use",
        "content": [
            {"type": "thinking", "thinking": "The user asks about Beijing's current weather. "
                                             "I should call get_weather."},
            {"type": "tool_use", "id": "call_00_0Pphq4uUjSAviHwonWBP6379",
             "name": "get_weather", "input": {"city": "北京"}},
        ],
        "usage": {"input_tokens": 300, "output_tokens": 55},
    },
    "tools_absent": {                         # 出口 B：只在 system 里描述格式
        "stop_reason": "end_turn",
        "text": '我将调用天气查询工具，查询北京当前的实时天气。\n\n'
                '<｜tool▁calls▁begin｜><｜tool▁call▁begin｜>get_weather'
                '<｜tool▁sep｜>{"city":"北京"}<｜tool▁call▁end｜><｜tool▁calls▁end｜>',
    },
    # 同一个实验更早跑的一次：system 里把格式写漏了 call_begin / calls_end，
    # 模型就照着**写错的那份**吐。说明格式是学来的行为，可以被 prompt 覆盖 ——
    # 但标记本身仍是词表里的原子条目，这一点覆盖不掉。
    "tools_absent_wrongfmt": {
        "text": '我先调用天气查询工具，获取北京当前的实时天气情况。\n\n'
                '<｜tool▁calls▁begin｜>get_weather<｜tool▁sep｜>{"city": "北京"}'
                '<｜tool▁call▁end｜>',
    },
}

# V4 换了代：DSML 编码。以下字面量读自公开的 V4 编码实现（只读字符串，未执行）
V4_DSML = {
    "tool_calls 块": '<{dsml_token}tool_calls> … </{dsml_token}tool_calls>',
    "一次调用":     '<{dsml_token}invoke name="{name}"> … </{dsml_token}invoke>',
    "一个实参":     '<{dsml_token}parameter name="{k}"> … </{dsml_token}parameter>',
    "工具结果":     '<tool_result>{content}</tool_result>',
    "关键变更":     "deepseek_v4 merges tool messages into user; "
                    "please preprocess with merge_tool_messages()",
    "另加":        "V4 有 tool_call_id / tool_use_id；V3.1 线上没有 id（靠位置对齐）",
}


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------

def rule(title):
    print()
    print("=" * 78)
    print(f"  {title}")
    print("=" * 78)


def sub(title):
    print(f"\n--- {title} " + "-" * max(0, 72 - len(title)))


def cp_detail(s):
    """把一个字符串逐字符拆成码位，用来暴露全角/半角的差别。"""
    return " ".join(f"{ch!r}=U+{ord(ch):04X}" for ch in s)


def name_of(ch):
    try:
        return unicodedata.name(ch)
    except ValueError:
        return "?"


def width(s):
    """终端显示宽度：CJK 全角算 2。"""
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def pad(s, n):
    return s + " " * max(1, n - width(s))


# --------------------------------------------------------------------------
# Layer 1 · 词表：为什么说「压进了词表」
# --------------------------------------------------------------------------

def layer1_real_tokenizer(path):
    """用真的 tokenizer.json 重算一遍。"""
    try:
        from tokenizers import Tokenizer
    except ImportError:
        print("  (没装 tokenizers，跳过。装一下或用默认的实测快照。)")
        return None
    tk = Tokenizer.from_file(path)
    print(f"  词表大小: {tk.get_vocab_size()}")
    out = {}
    for key in ("real", "fake"):
        e = tk.encode(FIXTURE_ENCODE[key]["text"])
        out[key] = {"ids": e.ids, "toks": [t.replace("Ġ", "Ġ") for t in e.tokens]}
        print(f"  {key:<5} → {len(e.ids):>2} tokens")
    return out


def layer1(fixture):
    rule("Layer 1 · 词表 —— 「工具调用被压进词表」是什么意思")

    sub("1.1 这两个字符是承重的")
    print(f"  真格式的竖线: {FW_BAR!r}  U+{ord(FW_BAR):04X}  {name_of(FW_BAR)}")
    print(f"  真格式的下划: {FW_USC!r}  U+{ord(FW_USC):04X}  {name_of(FW_USC)}")
    print(f"  假格式的竖线: '|'      U+{ord('|'):04X}      {name_of('|')}")
    print(f"  假格式的下划: '_'      U+{ord('_'):04X}      {name_of('_')}")
    print()
    real_marker = "<" + FW_BAR + "tool" + FW_USC + "calls" + FW_USC + "begin" + FW_BAR + ">"
    fake_marker = "<|tool_calls_begin|>"
    print(f"  {real_marker!r}  ==  {fake_marker!r}  ?  {real_marker == fake_marker}")
    print(f"  UTF-8 字节数: 真 {len(real_marker.encode()):>2}  vs  假 {len(fake_marker.encode()):>2}")
    print("  → 长得像没用。差一个码位，就是完全不同的 token。")

    sub("1.2 官方 added_tokens 里的工具族（id 是真值）")
    for tok, meta in sorted(TOOL_TOKENS.items(), key=lambda kv: kv[1]["id"]):
        flag = "special=True " if meta["special"] else "special=False"
        print(f"    id={meta['id']:>6}  {flag}  {tok!r}")

    print()
    print("  ★ special=False 这条比看起来重要：")
    print("    skip_special_tokens=True 只剥 special=True 的 token。")
    print("    所以 <｜tool▁calls▁begin｜> 这类标记**会留在解码后的字符串里** ——")
    print("    这正是服务端能把工具调用从文本里 parse 出来的前提。")
    print("    反过来，如果某个蒸馏模型把这几条从词表里丢了（真事：")
    print("    deepseek-ai/DeepSeek-R1-0528-Qwen3-8B 的 tokenizer.json 就没有它们），")
    print("    它的工具调用能力会直接崩 —— 挂任何外挂模型都补不回来。")

    sub("1.3 真跑一遍编码：12 vs 32")
    for key, label in (("real", "真格式"), ("fake", "ASCII 冒牌")):
        d = fixture[key]
        print(f"\n  [{label}] {d['text']}")
        print(f"    长度 : {len(d['ids'])} tokens")
        print(f"    ids  : {d['ids']}")
        print(f"    toks : {d['toks']}")
    print()
    print("  ★ 真格式里三个标记各占 **1 个 token**（128806 / 128814 / 128809）；")
    print("    ASCII 冒牌里它们碎成 9~10 个 token（'<','|','tool','_c','alls',…）。")
    print("    增删一个工具标记 = 增删一个词表条目。这就是「压进词表」的字面意思。")


# --------------------------------------------------------------------------
# Layer 2 · chat template：把一轮往返渲染成真正走线的字符串
# --------------------------------------------------------------------------

def render_v31(messages, tools_text=None, thinking=False, add_generation_prompt=False):
    """忠实复刻官方 V3.1 chat_template 的注释逻辑（工具路径）。"""
    out = []
    system_prompt = ""
    for m in messages:
        if m["role"] == "system":
            system_prompt += ("\n\n" if system_prompt else "") + m["content"]
    if tools_text:
        system_prompt += ("\n\n" if system_prompt else "") + tools_text

    out.append(BOS + system_prompt)          # 注意：V3.1 词表里没有 <｜System｜>

    is_tool = False
    is_last_user = False
    for m in messages:
        if m["role"] == "system":
            continue
        if m["role"] == "user":
            out.append("<｜User｜>" + m["content"])
            is_tool, is_last_user = False, True
        elif m["role"] == "assistant" and m.get("tool_calls"):
            if is_last_user:
                out.append("<｜Assistant｜></think>")
            is_last_user = False
            for i, tc in enumerate(m["tool_calls"]):
                head = "<｜tool▁calls▁begin｜>" if i == 0 else ""
                out.append(f"{head}<｜tool▁call▁begin｜>{tc['name']}"
                           f"<｜tool▁sep｜>{tc['arguments']}<｜tool▁call▁end｜>")
            out.append("<｜tool▁calls▁end｜>" + EOS)
        elif m["role"] == "assistant":
            if is_last_user:
                out.append("<｜Assistant｜>" + ("<think>  " if thinking else "</think>"))
                is_last_user = False
            if not is_tool:
                c = m["content"].split("</think>", 1)[1] if "</think>" in m["content"] else m["content"]
                out.append(c + EOS)
            else:
                out.append(m["content"] + EOS)
                is_tool = False
        elif m["role"] == "tool":
            is_last_user = False
            is_tool = True
            out.append("<｜tool▁output▁begin｜>" + m["content"] + "<｜tool▁output▁end｜>")

    if add_generation_prompt and is_last_user and not is_tool:
        out.append("<｜Assistant｜>" + ("<think>" if thinking else "</think>"))
    return "".join(out)


def layer2():
    rule("Layer 2 · chat template —— 一套模板怎么把调用写成 token")

    print("  模板来源：huggingface.co/deepseek-ai/DeepSeek-V3.1/tokenizer_config.json")
    print("  （官方 jinja 默认就是 thinking=False，也就是非思考模式）")

    sub("2.1 一个重要事实：模板本身不管 tools")
    print("  官方 jinja 里根本没有 tools 这个变量。工具清单是**服务端拼进 system** 的，")
    print("  模板只负责一件事：把已经发生的一次调用，写成 token 序列。")
    print("  → 「一个模型 + 一套 chat template + 一个 API 格式」里，")
    print("    chat template 是**序列化层**，不是决策层。")

    tools_text = (
        '# Tools\n'
        'You have access to the following tools:\n\n'
        '{"name": "get_weather", "description": "查询某个城市的实时天气", '
        '"parameters": {"city": "string"}}\n\n'
        'IMPORTANT: ALWAYS adhere to this exact format for tool use:\n'
        '<｜tool▁calls▁begin｜><｜tool▁call▁begin｜>function_name<｜tool▁sep｜>'
        'arguments<｜tool▁call▁end｜>…<｜tool▁calls▁end｜>'
    )
    msgs = [{"role": "system", "content": "你是一个天气助手。"},
            {"role": "user", "content": "北京现在天气怎么样？"}]

    sub("2.2 第一轮：用户提问 → 模型该吐调用")
    wire1 = render_v31(msgs, tools_text=tools_text, add_generation_prompt=True)
    print(f"  {wire1}")
    print()
    print("  把它切成人能读的：")
    print("    " + BOS + "               ← BOS（id=0）")
    print("    " + "<system 原文（含工具清单）>" + "   ← 没有 <｜System｜> 这个 token，就是裸文本")
    print("    " + "<｜User｜>北京现在天气怎么样？")
    print("    " + "<｜Assistant｜></think>              ← 生成提示，非思考模式也带 </think>")

    sub("2.3 模型吐出来的东西（= 出口 B 实测抓到的字符串）")
    call = ('<｜tool▁calls▁begin｜><｜tool▁call▁begin｜>get_weather'
            '<｜tool▁sep｜>{"city": "北京"}<｜tool▁call▁end｜><｜tool▁calls▁end｜>' + EOS)
    print(f"  {call}")
    print()
    print("  ★ 注意 <｜tool▁calls▁begin｜> 和 <｜tool▁call▁begin｜> 是**两个**标记。")
    print("    连续调多个工具时，只有第一个带 calls_begin，后面直接接 call_begin。")

    sub("2.4 第二轮：工具结果回灌")
    msgs2 = msgs + [
        {"role": "assistant", "content": None,
         "tool_calls": [{"name": "get_weather", "arguments": '{"city": "北京"}'}]},
        {"role": "tool", "content": '{"city": "北京", "temp_c": 23, "sky": "晴"}'},
    ]
    wire2 = render_v31(msgs2, tools_text=tools_text, add_generation_prompt=True)
    print(f"  …{wire2[len(wire1):]}")
    print()
    print("  ★ 这里有个真坑，模板自己就露出来了：")
    print("    加生成提示的条件是 add_generation_prompt and is_last_user and **not is_tool**。")
    print("    刚回灌完工具结果时 is_tool=True，所以**不会**补 <｜Assistant｜></think>。")
    print("    服务端以为自己在接着写 assistant，其实模型看到的提示和前一轮不一样。")
    print("    → 这类错位就是「一套 chat template」的真实摩擦成本。")


# --------------------------------------------------------------------------
# Layer 3 · API 的两个出口
# --------------------------------------------------------------------------

def call_api(body):
    import httpx
    base = os.environ["ANTHROPIC_BASE_URL"].rstrip("/")
    tok = os.environ["ANTHROPIC_AUTH_TOKEN"]
    h = {"x-api-key": tok, "anthropic-version": "2023-06-01",
         "content-type": "application/json"}
    r = httpx.post(base + "/v1/messages", headers=h, json=body, timeout=180)
    r.raise_for_status()
    return r.json()


def layer3(live):
    rule("Layer 3 · 同一个模型，两个出口")

    tools = [{"name": "get_weather", "description": "查询某个城市的实时天气",
              "input_schema": {"type": "object",
                               "properties": {"city": {"type": "string"}},
                               "required": ["city"]}}]
    q = "北京现在天气怎么样？"

    if live:
        print(f"  端点 host : {os.environ['ANTHROPIC_BASE_URL'].split('/')[2]}")
        print(f"  请求 model: {os.environ.get('ANTHROPIC_MODEL')}")
        print(f"  凭证来源  : 环境变量 ANTHROPIC_AUTH_TOKEN（值不打印）")

        sub("3.1 出口 A —— 声明 tools（走 API 格式）")
        ra = call_api({"model": os.environ["ANTHROPIC_MODEL"], "max_tokens": 512,
                       "tools": tools, "messages": [{"role": "user", "content": q}]})
        print(f"  实际返回 model: {ra.get('model')}")
        print(f"  stop_reason   : {ra.get('stop_reason')}")
        print("  content       :")
        print("    " + json.dumps(ra["content"], ensure_ascii=False, indent=2)[:900])
        real = {"reported_model": ra.get("model"), "stop_reason": ra.get("stop_reason"),
                "content": ra["content"], "usage": ra.get("usage")}
    else:
        print("  （离线：下面是 2026-10-08 实测抓取的真实响应）")
        real = FIXTURE_LIVE["tools_declared"]
        print(f"  请求 model    : {FIXTURE_LIVE['requested_model']}")
        print(f"  实际返回 model: {real.get('reported_model', FIXTURE_LIVE['reported_model'])}")
        print(f"  stop_reason   : {real['stop_reason']}")
        print("  content       :")
        print("    " + json.dumps(real["content"], ensure_ascii=False, indent=2))

    sub("3.2 出口 B —— 不声明 tools，只在 system 里描述格式")
    sys_p = ("你可以调用以下工具。调用格式：\n"
             "<｜tool▁calls▁begin｜><｜tool▁call▁begin｜>函数名<｜tool▁sep｜>{参数JSON}"
             "<｜tool▁call▁end｜><｜tool▁calls▁end｜>\n"
             "可用工具：\n"
             '{"name":"get_weather","description":"查询某个城市的实时天气",'
             '"parameters":{"city":"城市名"}}')
    if live:
        rb = call_api({"model": os.environ["ANTHROPIC_MODEL"], "max_tokens": 512,
                       "system": sys_p,
                       "messages": [{"role": "user",
                                     "content": "北京现在天气怎么样？先说一句你要干什么，然后给出调用。"}]})
        text = "".join(c.get("text", "") for c in rb["content"] if c["type"] == "text")
    else:
        text = FIXTURE_LIVE["tools_absent"]["text"]
    print(f"  {text}")
    print()
    markers = [t for t in TOOL_TOKENS if t in text]
    print(f"  ★ 这段是 **text block**，没有任何 API 层的 tool 解析 —— 里面躺着的")
    print(f"    {markers}")
    print(f"    就是 Layer 1 词表里那几个 id 的**字面回显**。")
    print()
    print("  ★ 附带一个反证（同样是实测）：如果把 system 里的格式**写漏**一截")
    print("    （少写 call_begin / calls_end），模型就照着**写错的那份**吐：")
    print(f"      {FIXTURE_LIVE['tools_absent_wrongfmt']['text'].splitlines()[-1]}")
    print("    说明「什么时候吐哪个标记」是**学来的行为、可被 prompt 覆盖**；")
    print("    但标记本身是词表里的原子条目 —— 这一点覆盖不掉。")

    sub("3.3 这才是重点")
    print("  出口 A 和出口 B 是**同一个模型、同一份权重**。差别只在：")
    print("    A：API 层认出了那几个 token，把它们折叠成一个结构化的 tool_use 块；")
    print("    B：没人折叠，于是它们以原文躺在 text 里。")
    print()
    print("  → 从头到尾**没有第二个模型**在「指导怎么用工具」。")
    print("    那份能力在权重和词表里；API 格式只是它的一个出口。")


# --------------------------------------------------------------------------
# Layer 4 · harness：把工具调用接起来的那段代码里没有模型
# --------------------------------------------------------------------------

def layer4():
    rule("Layer 4 · harness —— 把调用接起来的那段代码里，没有模型")

    def get_weather(city):
        table = {"北京": {"city": "北京", "temp_c": 23, "sky": "晴"},
                 "上海": {"city": "上海", "temp_c": 26, "sky": "多云"}}
        return table.get(city, {"error": f"unknown city: {city}"})

    registry = {"get_weather": {"fn": get_weather, "required": ["city"]}}

    def dispatch(name, args):
        # ---- 这一段全是确定性代码：查表、校验、执行、报错 ----
        if name not in registry:
            return {"error": f"unknown tool: {name}"}
        missing = [k for k in registry[name]["required"] if k not in args]
        if missing:
            return {"error": f"missing required args: {missing}"}
        return registry[name]["fn"](**args)
        # ---- 没有任何模型调用 ----

    print("  registry  = " + json.dumps({k: v["required"] for k, v in registry.items()}))
    print()
    for name, args in (("get_weather", {"city": "北京"}),
                       ("get_stock", {"symbol": "AAPL"}),      # 不存在的工具
                       ("get_weather", {})):                    # 缺实参
        print(f"  dispatch({name!r}, {args}) → {dispatch(name, args)}")
    print()
    print("  ★ 注意后两行：**错误是 harness 报的，不是模型报的。**")
    print("    「校验实参、拒绝未知工具」这件事，一份 registry 就够了。")
    print("    这也正是 HW1 要求「不用框架、只用 chat completion」的意思 ——")
    print("    要你自己把这一层写成代码，而不是再挂一个模型上去。")


# --------------------------------------------------------------------------
# Layer 5 · 收尾：Gorilla 当年那五格，现在在哪
# --------------------------------------------------------------------------

def layer5():
    rule("Layer 5 · Gorilla 当年干的活，现在谁在干")
    rows = [
        ("「怎么调」的格式",  "词表 + chat template", f"<｜tool▁calls▁begin｜> = id 128806", "❌ 权重里"),
        ("「调哪个」（工具多）", "harness 的检索层",    "tool search / deferred tools / MCP discovery", "❌ 检索，不是模型"),
        ("「实参」填对",       "基座 + 约束解码",      "V3.1 的 Strict Function Calling（Beta API）",  "❌ 解码器"),
        ("「多轮 / 规划」",    "harness 循环 + 模型推理", "Layer 4 那个 while 循环",                   "⚠️ 各一半"),
        ("权限 / 落盘 / 截断",  "确定性代码",          "hooks、权限层",                              "❌ 代码"),
    ]
    for a, b, c, d in rows:
        print(f"  {pad(a, 22)}→ {pad(b, 22)}{pad(c, 46)}{d}")
    print()
    print("  V4 又换了一次代 —— 工具协议从「特殊 token」改成 DSML 标记：")
    for k, v in V4_DSML.items():
        print(f"    {k:<12}: {v}")
    print()
    print("  ★ 三代看下来，规律是同一条：**工具协议住在 chat template 和词表里，")
    print("    不住在某个外挂模型里。** 所以「有没有一个 Gorilla」这个问题，")
    print("    答案是那个位置本身被取消了 —— Gorilla 是「模型还不够会用工具」")
    print("    时代的补课模型；这一代的答案是「一个模型 + 一套模板 + 一个格式」。")


# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="DeepSeek 工具调用解剖")
    ap.add_argument("--live", action="store_true", help="真打 API（读 ANTHROPIC_* 环境变量）")
    ap.add_argument("--tokenizer", metavar="PATH", help="用真 tokenizer.json 重算 Layer 1")
    ap.add_argument("--fetch-tokenizer", action="store_true", help="下载官方 tokenizer.json")
    ap.add_argument("--layer", type=int, help="只跑某一层 (1-5)")
    args = ap.parse_args()

    cache = os.path.expanduser("~/.cache/deepseek-demo/tokenizer.json")
    if args.fetch_tokenizer:
        import urllib.request
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        url = ("https://huggingface.co/deepseek-ai/DeepSeek-V3.1/raw/main/tokenizer.json")
        print(f"  下载 {url}\n  → {cache}")
        urllib.request.urlretrieve(url, cache)
        print(f"  完成，{os.path.getsize(cache)} bytes")
        return

    fixture = dict(FIXTURE_ENCODE)
    tk_path = args.tokenizer or (cache if os.path.exists(cache) else None)
    if tk_path:
        got = layer1_real_tokenizer(tk_path)
        if got:                     # 用真 tokenizer 覆盖快照
            for k in ("real", "fake"):
                fixture[k] = {**FIXTURE_ENCODE[k], **got[k]}

    want = (lambda n: args.layer in (None, n))
    if want(1): layer1(fixture)
    if want(2): layer2()
    if want(3): layer3(args.live)
    if want(4): layer4()
    if want(5): layer5()
    print()


if __name__ == "__main__":
    main()
