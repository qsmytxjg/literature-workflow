import json
import urllib.request
import urllib.error
import tiktoken
import os
import time

# ========== 配置区域 ==========
API_URL = "http://1.95.142.151:3000/v1/chat/completions"
API_KEY = "sk-JNnrFZlQG3e8KN67CVuP1kCizUQYNtjFVi6ck7HWSE94KOFI"   # ← 换成你的
MODEL = "claude-opus-4-6"

paper_dir = "/mnt/d/1-PhD_Research/deepread/Huang et al_2026_IRES–cargo interplay structurally modulates circular RNA translation"
final_prompt_path = os.path.join(paper_dir, "final_prompt.md")
output_path = os.path.join(paper_dir, "literature_note_raw-1.md")

# 每段最大 tokens（安全值）
MAX_TOKENS_PER_CHUNK = 12000
# =================================


# 计算 tokens
def count_tokens(text):
    enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))


# 切分文本为 token-safe 块
def split_into_chunks(text, max_tokens=MAX_TOKENS_PER_CHUNK):
    enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(text)

    chunks = []
    for i in range(0, len(tokens), max_tokens):
        chunk_tokens = tokens[i:i + max_tokens]
        chunk_text = enc.decode(chunk_tokens)
        chunks.append(chunk_text)

    return chunks


# 调用 API
def call_api(prompt):
    payload = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 4096,
        "stream": False
    }).encode("utf-8")

    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "curl/7.88.1"
        },
        method="POST"
    )

    with urllib.request.urlopen(req, timeout=180) as resp:
        result = json.loads(resp.read())
        return result["choices"][0]["message"]["content"]


# ========== 主流程 ==========
print("📄 读取 final_prompt.md ...")
with open(final_prompt_path, "r", encoding="utf-8") as f:
    full_prompt = f.read()

total_tokens = count_tokens(full_prompt)
print(f"📏 总 tokens: {total_tokens}")

print("✂️ 正在切分为多个 chunk ...")
chunks = split_into_chunks(full_prompt)
print(f"📦 共 {len(chunks)} 个 chunk")

all_outputs = []

for idx, chunk in enumerate(chunks):
    print(f"\n🚀 发送 chunk {idx+1}/{len(chunks)} ...")
    try:
        reply = call_api(chunk)
        all_outputs.append(reply)
        print(f"✅ chunk {idx+1} 完成 ({len(reply)} 字符)")
    except Exception as e:
        print(f"❌ chunk {idx+1} 出错: {e}")
        break

    time.sleep(1)  # 避免过快请求

# 拼接所有回复
final_output = "\n\n".join(all_outputs)

with open(output_path, "w", encoding="utf-8") as f:
    f.write(final_output)

print("\n🎉 全部分段处理完成！")
print(f"📁 已保存到: {output_path}")
