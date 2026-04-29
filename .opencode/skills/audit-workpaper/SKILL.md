---
name: audit-workpaper
version: 1.0.0
updated: 2026-04-29
description: 审计工作底稿管理工具。自动记录审计轨迹、生成结构化工作底稿、支持审计复核和质量控制。当执行审计工作时自动调用，记录每次查询、验证的时间戳和操作记录。
---

# 审计工作底稿管理

## 使用场景

### 自动调用
- `project-audit` skill 执行时自动调用
- 每次互联网验证时自动记录
- 每次文档读取时自动记录

### 直接调用
- 用户要求查看审计轨迹时
- 生成工作底稿汇总时
- 审计复核时

---

## 工作底稿结构

```
审计工作底稿/
├── 00_审计日志.json              # 完整操作日志
├── 01_项目基本情况/
│   ├── 文档清单.md
│   ├── 信息提取记录.json
│   └── 证据文件/
├── 02_真实性验证/
│   ├── 招投标查询记录.json
│   ├── 立项查询记录.json
│   └── 验证结果截图/
├── 03_证件核查/
├── 04_重复融资核查/
├── 05_资本金核查/
├── 06_贷款流向核查/
├── 07_还款来源核查/
├── 08_回款能力分析/
├── 09_信用风险评估/
└── 10_风险识别/
```

---

## 核心功能

### 1. 审计日志记录

**自动记录内容**：
```json
{
  "timestamp": "2026-04-29T14:30:00+08:00",
  "step": "02_真实性验证",
  "action": "web_search",
  "query": "某某项目 招标公告 site:ggzy.gov.cn",
  "result_count": 5,
  "sources": ["url1", "url2"],
  "operator": "Claude",
  "duration_ms": 1234
}
```

### 2. 验证记录管理

**互联网验证记录**：
```json
{
  "verification_id": "V001",
  "timestamp": "2026-04-29T14:30:00+08:00",
  "verification_type": "招投标信息",
  "search_query": "某某项目 招标公告",
  "search_results": [
    {
      "title": "某某项目招标公告",
      "url": "https://...",
      "source": "全国公共资源交易平台",
      "date": "2025-03-15",
      "key_info": {
        "project_name": "某某项目",
        "investment": "5000万元",
        "location": "某市某区"
      }
    }
  ],
  "verification_result": "一致",
  "notes": "项目名称、投资规模与融资材料一致"
}
```

### 3. 文档读取记录

**文档访问记录**：
```json
{
  "timestamp": "2026-04-29T14:25:00+08:00",
  "file_path": "./documents/可研报告.pdf",
  "file_hash": "sha256:abc123...",
  "file_size": 1234567,
  "pages_read": [1, 2, 5, 10],
  "extracted_info": {
    "project_name": "某某项目",
    "total_investment": "5000万元"
  }
}
```

### 4. 证据链管理

**证据链记录**：
```json
{
  "finding_id": "F001",
  "issue": "资本金未到位",
  "evidence_chain": {
    "document_evidence": {
      "file": "贷款合同.pdf",
      "page": 5,
      "content": "资本金应于放款前到位",
      "hash": "sha256:..."
    },
    "web_verification": {
      "verification_id": "V005",
      "query": "某某项目 资本金",
      "result": "未查询到资本金到位公告"
    },
    "logical_reasoning": "合同要求资本金先行到位，但未查询到相关证明，存在资本金不实风险"
  }
}
```

---

## 使用方法

### 初始化工作底稿

```python
from pathlib import Path
import json
from datetime import datetime

def init_workpaper(audit_name: str, base_dir: str = "./审计工作底稿"):
    """初始化审计工作底稿目录"""
    base = Path(base_dir) / audit_name
    
    # 创建目录结构
    steps = [
        "01_项目基本情况",
        "02_真实性验证",
        "03_证件核查",
        "04_重复融资核查",
        "05_资本金核查",
        "06_贷款流向核查",
        "07_还款来源核查",
        "08_回款能力分析",
        "09_信用风险评估",
        "10_风险识别"
    ]
    
    for step in steps:
        (base / step).mkdir(parents=True, exist_ok=True)
    
    # 初始化审计日志
    log_file = base / "00_审计日志.json"
    log_file.write_text(json.dumps({
        "audit_name": audit_name,
        "start_time": datetime.now().isoformat(),
        "logs": []
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    
    return base
```

### 记录操作日志

```python
def log_action(workpaper_dir: Path, step: str, action: str, **kwargs):
    """记录审计操作"""
    log_file = workpaper_dir / "00_审计日志.json"
    data = json.loads(log_file.read_text(encoding="utf-8"))
    
    data["logs"].append({
        "timestamp": datetime.now().isoformat(),
        "step": step,
        "action": action,
        **kwargs
    })
    
    log_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
```

### 记录验证结果

```python
def log_verification(workpaper_dir: Path, step: str, verification_data: dict):
    """记录互联网验证结果"""
    step_dir = workpaper_dir / step
    verification_file = step_dir / f"验证记录_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    verification_file.write_text(
        json.dumps(verification_data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    
    # 同时记录到审计日志
    log_action(workpaper_dir, step, "verification", 
               verification_id=verification_data.get("verification_id"))
```

### 生成工作底稿汇总

```python
def generate_workpaper_summary(workpaper_dir: Path) -> str:
    """生成工作底稿汇总报告"""
    log_file = workpaper_dir / "00_审计日志.json"
    data = json.loads(log_file.read_text(encoding="utf-8"))
    
    summary = f"""# 审计工作底稿汇总
    
**审计项目**：{data['audit_name']}  
**开始时间**：{data['start_time']}  
**操作记录数**：{len(data['logs'])}

## 操作统计

"""
    
    # 统计各步骤操作次数
    step_counts = {}
    for log in data["logs"]:
        step = log["step"]
        step_counts[step] = step_counts.get(step, 0) + 1
    
    for step, count in sorted(step_counts.items()):
        summary += f"- {step}: {count} 次操作\n"
    
    return summary
```

---

## 与 project-audit 集成

在 `project-audit` skill 中自动调用：

```python
# 审计开始时
workpaper_dir = init_workpaper(project_name)

# 每次互联网验证时
verification_data = {
    "verification_id": "V001",
    "timestamp": datetime.now().isoformat(),
    "search_query": query,
    "search_results": results
}
log_verification(workpaper_dir, "02_真实性验证", verification_data)

# 每次读取文档时
log_action(workpaper_dir, "01_项目基本情况", "read_document",
           file_path=file_path, file_hash=calculate_hash(file_path))
```

---

## 输出格式

### 审计日志（JSON）
- 完整的操作时间线
- 可追溯每个操作
- 支持审计复核

### 验证记录（JSON）
- 结构化的验证结果
- 包含搜索关键词、结果来源
- 支持证据链构建

### 工作底稿汇总（Markdown）
- 人类可读的汇总报告
- 统计各步骤完成情况
- 快速定位关键信息

---

## 质量控制

### 完整性检查
- 检查十步法是否全部执行
- 检查每步是否有操作记录
- 检查关键验证是否完成

### 时效性检查
- 检查文档读取时间
- 检查验证查询时间
- 确保信息时效性

### 证据链检查
- 检查每个发现是否有完整证据链
- 检查文档证据是否可追溯
- 检查互联网验证是否有效
