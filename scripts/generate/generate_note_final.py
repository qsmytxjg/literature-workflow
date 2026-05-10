#!/usr/bin/env python3
"""用 final_prompt.md 调用 vLLM API (claude-opus-4-6) 生成文献笔记"""

import requests
import json
import time

PAPER_DIR = "/mnt/d/1-PhD_Research/deepread/Huang et al_2026_IRES–cargo interplay structurally modulates circular RNA translation"
OUTPUT_FILE = f"{PAPER_DIR}/literature_note.md"

API_URL = "http://1.95.142.151:3000/v1/chat/completions"
API_KEY = "sk-JNnrFZlQG3e8KN67CVuP1kCizUQYNtjFVi6ck7HWSE94KOFI"
MODEL = "claude-opus-4-6"

# 读取 final_prompt.md
with open(f"{PAPER_DIR}/final_prompt.md", "r", encoding="utf-8") as f:
    prompt_content = f.read()

# 构建消息
messages = [
    {
        "role": "user",
        "content": prompt_content
    }
]

payload = {
    "model": MODEL,
    "messages": messages,
    "max_tokens": 16000,
    "temperature": 0.3,
    "stream": False
}

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

print(f"开始调用 vLLM API (model={MODEL})...")
print(f"Prompt 长度: {len(prompt_content)} chars")

start = time.time()
resp = requests.post(API_URL, headers=headers, json=payload, timeout=600)
elapsed = time.time() - start

print(f"请求完成，耗时 {elapsed:.1f}s，状态码: {resp.status_code}")

if resp.status_code != 200:
    print(f"错误: {resp.text}")
    exit(1)

result = resp.json()
content = result["choices"][0]["message"]["content"]

# 写入文件
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(content)

print(f"✅ 笔记已写入: {OUTPUT_FILE}")
print(f"   内容长度: {len(content)} chars")
