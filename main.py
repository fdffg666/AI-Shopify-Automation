import os
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量（存放AI接口密钥，避免硬编码）
load_dotenv()

# ===================== 1. 核心配置（限定工作区，保证安全） =====================
# 项目根目录（限定AI操作范围，绝对不越界）
ROOT_DIR = Path(__file__).parent
# 各子目录路径
CONTEXT_DIR = ROOT_DIR / "_context"
OUTPUTS_DIR = ROOT_DIR / "outputs"
TEMPLATES_DIR = ROOT_DIR / "templates"
PROJECTS_DIR = ROOT_DIR / "projects"

# 确保目录存在
for dir_path in [CONTEXT_DIR, OUTPUTS_DIR, TEMPLATES_DIR,PROJECTS_DIR]:
    dir_path.mkdir(exist_ok=True)


# ===================== 2. 读取上下文规则（让AI懂业务、守规则） =====================
def load_context():
    """读取所有上下文文件，拼接成Prompt前缀"""
    context_prompt = "# 以下规则按优先级排列，冲突时以前面的为准\n"
    # 按优先级读取上下文文件
    context_files = ["about_me.md", "voice_style.md", "working_rules.md"]
    for file_name in context_files:
        file_path = CONTEXT_DIR / file_name
        if file_path.exists():
            with open(file_path, "r", encoding="utf-8") as f:
                context_prompt += f"\n## {file_name}\n{f.read()}\n"
    return context_prompt


# ===================== 3. 调用免费AI接口（零成本，不用付费） =====================
def call_ai(prompt):
    """调用免费AI接口（这里用豆包免费版，也可换Claude免费版）"""
    api_key = os.getenv("DOUBAO_API_KEY")
    url = "https://api.doubao.com/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "doubao-pro",  # 免费版模型
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,  # 低随机性，保证输出稳定
        "max_tokens": 4000
    }

    try:
        response = requests.post(url, json=data, headers=headers, timeout=30)
        response.raise_for_status()  # 抛出HTTP错误
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"AI调用失败：{e}")
        return None


# ===================== 4. 跨境电商核心任务（可复用，直接调用） =====================
def generate_amazon_listing(product_info):
    """生成亚马逊Listing（复刻教程的核心任务）"""
    # 1. 读取上下文规则ssssss
    context = load_context()

    # 2. 拼接任务Prompt（结合模板+上下文）
    task_prompt = f"""
{context}

# 具体任务：生成亚马逊Listing
## 产品信息
{product_info}

## 输出要求
1. 标题（200字符内，含核心关键词）
2. 5条Bullet Points（每条200字符内，聚焦卖点）
3. 产品描述（2000字符内，含使用场景）
4. Search Terms（250字节内，无重复关键词）
5. 所有内容用美式英语，符合亚马逊规则
6. 输出格式为Markdown，标注字符数
"""

    # 3. 调用AI生成内容
    result = call_ai(task_prompt)
    if not result:
        return None

    # 4. 自动保存成果（按规则命名，归档到outputs）
    file_name = f"{time.strftime('%Y-%m-%d')}_amazon_listing.md"
    output_path = OUTPUTS_DIR / file_name
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(result)

    print(f"Listing生成完成，保存到：{output_path}")
    return output_path


def analyze_reviews(review_text):
    """竞品评论分析（教程核心任务2）"""
    context = load_context()
    task_prompt = f"""
{context}

# 具体任务：竞品评论分析
## 评论数据
{review_text}

## 输出要求
1. 提取前5个高频正面评价（附代表性评论）
2. 提取前5个高频负面评价（附代表性评论）
3. 给出3条可落地的选品/产品优化建议
4. 输出格式为Markdown，标题为「XX品类竞品评论洞察报告」
"""
    result = call_ai(task_prompt)
    if not result:
        return None

    file_name = f"{time.strftime('%Y-%m-%d')}_review_analysis.md"
    output_path = OUTPUTS_DIR / file_name
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(result)

    print(f"评论分析完成，保存到：{output_path}")
    return output_path


# ===================== 5. 主函数（一键执行） =====================
if __name__ == "__main__":
    # 示例1：生成亚马逊Listing（替换成真实产品信息即可）
    product_info = """
产品名称：硅胶食品收纳袋
核心参数：可重复使用、耐高温、密封防漏、食品级硅胶
目标品类：Home & Kitchen > Storage & Organization
核心关键词：silicone food storage bags, reusable storage bags
"""
    generate_amazon_listing(product_info)

    # 示例2：分析竞品评论（替换成真实评论即可）
    # review_text = "评论1：袋子密封很好，但是有点小... 评论2：加热后没异味，很实用..."
    # analyze_reviews(review_text)