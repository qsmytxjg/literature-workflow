---
name: invoice-reimbursement
description: 报销发票整理技能。当用户提到报销发票整理、发票录入、从PDF提取报销数据、处理发票文件时激活。执行以下工作：(1)扫描文件夹中所有PDF发票（跳过已提交）；(2)用pdfplumber提取每张发票的明细；(3)查询reagent-catalog.md自动填充货号，若无则去官网搜索；(4)验证每行含税单价×数量=发票总金额；(5)每个发票生成一个xls文件（Row1标题 Row2备注 Row3表头 Row4+数据）；(6)同时生成汇总markdown；(7)重命名原始PDF。货号优先用发票上的，没有则用catalog，搜不到则留空（不用填"-"）。CAS号无则留空。
---

# 报销发票整理技能

## 核心工作流

1. 扫描文件夹中所有 PDF 发票（跳过"已提交"子文件夹）
2. 用 `pdfplumber` 提取每张发票明细
3. **查 reagent-catalog.md 自动填充货号**（关键优化）
4. 计算含税单价并验证：`含税单价 × 数量 = 发票总金额`（误差 < 0.1）
    **公式：`含税单价 = PDF_extract_单价 × (1 + 税率)`**
    **不要直接用 PDF "单价" 列的值！** 该列在发票中通常是不含税的
5. 生成 Excel 文件（每张发票一个 `.xls`，可直接上传）
6. 重命名原始 PDF
7. 生成汇总 markdown

## 货号自动填充规则

**优先使用 reagent-catalog.md 中的货号表**，匹配关键词自动填充。

匹配逻辑：
- `EPIJET` / `亚硫酸盐` → K1461（Thermo Fisher）
- `T4 PNK` / `T4多聚核苷酸激酶` → M0201L（NEB）
- `BlpI` → R0585S（NEB）
- `HEPES` → SL6056（Sigma）
- `Shuffle` / `感受态细胞` → EC2031S（北京博迈德/唯地）
- `Lipofectamine` / `RNAiMAX` → 13778100（Thermo）
- `KOD` / `MasterMix` → SMK-101（TOYOBO）
- `661W` / `培养基` → SNLM-252（南京嘉誉达）

**发票上有货号 → 用发票上的**
**发票上无货号 → 用 reagent-catalog.md 中的记录**
**catalog 中也没有 → 去官网搜索（优先级见下方），搜到了追加到 reagent-catalog.md**
**实在搜不到 → 留空（不用填 `-`），在 markdown 中标注"⚠️ 待确认"**

详细货号表见：`references/reagent-catalog.md`

## Excel 模板

**模板路径**：`D:\1-PhD_Research\报销流程\2026.03\PurchaseBySelfTemplate.xls`（xls 格式，财务系统要求）

**列结构**（12列）：
```
供应商名称* → 购置日期* → 发票号 → 商品名称* → 品牌* → 数量* → 单价(元)* → 包装单位* → 规格* → 货号* → CAS号 → 危化品备注
```

**写入规则**：
- Row 1: 标题（合并A1:L1）
- Row 2: 备注
- Row 3: 表头
- **Row 4+：数据行**（从第4行开始写，不要覆盖表头）
- 单价 = **含税单价**
- 货号无则留空（不用填 `-`）
- **其他字段无则填 `-`**（不用留空）

**规格与单位填写规则**：
- 发票上规格和单位合并写的（如 `1ml×5支/包`、`0.1ml/支`），**按斜杠 `/` 拆分**：
  - `1ml×5支/包` → **规格=1ml×5支**，**单位=包**
  - `0.1ml/支` → **规格=0.1ml**，**单位=支**
  - `100ul×20包` → **规格=100ul×20**，**单位=包**
- 单位列只填包装单位本身（如 `包`、`支`、`瓶`、`ml`），**不要重复**
- 如果发票上单位列写的和斜杠后一致，以发票原单位列为准

**工具**：使用 `xlwt` 生成 `.xls` 文件（财务系统要求 xls 格式）

## 文件命名格式

**Excel/XLS 输出**：
```
{供应商简称(6字)}_{价税合计(2位小数)}元_{发票号码}_{YYYYMMDD}.xls
```

**PDF 重命名**：
```
{供应商简称}_{价税合计(2位小数)}元_{发票号码}_{YYYYMMDD}.pdf
```

供应商简称参考：
- 英潍捷基（上海）贸易有限公司 → 英潍捷基
- 南京锐达希生物科技有限公司 → 南京锐达希
- 北京博迈德基因技术有限公司 → 北京博迈德
- 南京金益柏生物科技有限公司 → 南京金益柏
- 南京嘉誉达生物科技有限公司 → 南京嘉誉达

## 货号官网搜索指引

当 reagent-catalog.md 中找不到货号时，按以下顺序去官网搜索：

### 常用供应商官网搜索 URL

| 品牌 | 官网搜索地址 |
|------|------------|
| Thermo Fisher | `https://www.thermofisher.cn/order/catalog/search/` |
| NEB | `https://www.neb.com/en-us/products/` |
| Sigma-Aldrich | `https://www.sigmaaldrich.com/catalog/product/` |
| TOYOBO | `https://www.toyobo.cn/enze/` |
| Invitrogen | `Thermo Fisher 子品牌，搜索同上 |
| 北京博迈德/唯地生物 | `https://www.weidibio.com/display.php?id=550` |

### 搜索方法
1. 打开官网，在搜索框输入**商品英文名**或**关键词**
2. 找到商品页后，catalog number 通常在页面顶部或规格表中
3. 找到后追加到 reagent-catalog.md

### 搜索示例
- `EPIJET bisulfite conversion` → Thermo Fisher → 货号 K1461
- `Shuffle T7-B competent E.coli` → NEB 或唯地 → 货号 EC2031S
- `KOD One PCR MasterMix` → TOYOBO → 货号 SMK-101

### 搜索关键词组合
```
{商品名} {品牌} catalog number
{英文名} {brand} cat#
{商品名} 货号 site:thermofisher.cn
```



```python
import pdfplumber

with pdfplumber.open('invoice.pdf') as pdf:
    text = pdf.pages[0].extract_text()
    print(text)
```

### 关键字段提取
- **发票号**：`发票号码：26312000000557870596`
- **日期**：`开票日期：2026年01月29日` → `2026-01-29`
- **供应商**：`销 方 ... 名称：英潍捷基（上海）贸易有限公司`
- **税率**：`税率/征收率` 列，通常 `13%` 或 `1%`
- **含税单价**：`不含税单价 × (1 + 税率)`

## 汇总 Markdown

生成路径：`<文件夹>/YYYY.MM_报销汇总_{总金额}元_待提交.md`

**内容必须包含（6项）：**
- 汇总表（含验证公式）
- 逐张发票明细
- **处理结果汇总**（见下方结构）
- **货号来源统计**（见下方结构）
- 货号来源说明（发票上有/来自 catalog/来自官网搜索）
- ⚠️ 待确认清单（找不到货号的品项）

### 处理结果汇总

每批发票处理完成后，在汇总文件开头附上结构化结果表：

```
## 处理结果汇总
- ✅ 验证通过：{N}行
- ❌ 验证失败：{M}行（{发票号}，第{行号}行，含税单价×数量≠总额，差异{XXX}元）
- ⚠️ 货号待确认：{K}行
```

验证失败示例：
```
❌ 验证失败：1行（发票号 26312000000557870596，第5行，含税单价×数量=8.50≠总额8.00，差异0.50元）
```

### 货号来源统计

在汇总文件中加入统计段落：

````markdown
## 货号来源统计
- 来自发票原件：{N}个
- 来自 reagent-catalog：{N}个
- 来自官网搜索：{N}个
- ⚠️ 待确认（未找到）：{N}个
  - 品名：{品名}，供应商：{供应商}，发票号：{号码}
````

> **复盘目的**：统计「官网搜索」和「待确认」品项，下次遇到同类供应商/品名时优先查官网，节省时间。



生成路径：`<文件夹>/YYYY.MM_报销汇总_{总金额}元_待提交.md`

## 快速命令

```bash
# 扫描发票文件夹
ls -la "/mnt/d/报销流程/2026.03/" | grep -v 已提交

# 提取单张发票
python3 -c "
import pdfplumber
with pdfplumber.open('invoice.pdf') as pdf:
    print(pdf.pages[0].extract_text())
"

# 读取 reagent catalog
cat /home/ubuntu22/.openclaw/skills/invoice-reimbursement/references/reagent-catalog.md
```

## 货号确认状态

| 商品 | 货号 | 状态 |
|------|------|------|
| 亚硫酸盐 EPIJET | K1461 | ✅ 已确认 |
| T4 PNK | M0201L | ✅ 已确认 |
| BlpI | R0585S | ✅ 已确认 |
| HEPES缓冲液 | SL6056 | ✅ 已确认 |
| Shuffle T7-B | EC2031S | ✅ 已确认 |
| RNAiMAX | 13778100 | ✅ 已确认 |
| KOD One MasterMix | SMK-101 | ✅ 已确认 |
| 661W培养基 | SNLM-252 | ✅ 已确认 |
