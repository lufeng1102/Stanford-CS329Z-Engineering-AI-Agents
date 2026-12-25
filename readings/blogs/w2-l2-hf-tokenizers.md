# Tokenizers（Hugging Face LLM Course · Chapter 2.4）

> 原文：[huggingface.co/learn/llm-course/en/chapter2/4](https://huggingface.co/learn/llm-course/en/chapter2/4)  
> 课：CS329Z Lecture 2 p23 Further Reading。采集：2026-09-29。

Tokenizer 把生文本变成模型能吃的数字。目标：词表紧、还带着意义。

## Word-based

按空格切，再映成 ID。问题：词表爆炸；dog/dogs、run/running 当成无关 ID；没见过的词变 `[UNK]`。未知多就是信息丢了。

## Character-based

按字符切。词表小、几乎总能拼出来。代价：单字符往往没意义（中文例外）；序列变很长。

## Subword

常见词整段留着，罕见词拆成有用的块。「tokenization」→ `token` + `ization`。覆盖高、词表适中、几乎没有 UNK。黏着语（如土耳其语）尤其需要。

课上会碰到的方案：

- Byte-level BPE（GPT-2）
- WordPiece（BERT）
- SentencePiece / Unigram（多语言模型）

## 加载与编解码

和模型一样：`from_pretrained()` / `save_pretrained()`。`AutoTokenizer.from_pretrained("bert-base-cased")` 会按名字选对类。调用得到 `input_ids`、`token_type_ids`、`attention_mask`。

编码两步：切成 token，再映成 ID。必须和训练时同一套规则和词表。BERT WordPiece 例子：`"transformer"` → `"transform"` + `"##er"`。`decode()` 把 ID 拼回可读文本，生成 / 翻译 / 摘要都靠这一步。
