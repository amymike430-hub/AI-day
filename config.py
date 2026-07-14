"""
Configuration file for AI News Collector.
Contains all settings: sources, categories, API keys, and paths.
"""

import os
from pathlib import Path

# ==================== PATHS ====================
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = DATA_DIR / "logs"
HISTORY_FILE = DATA_DIR / "history.json"
OUTPUT_DIR = BASE_DIR / "daily_news"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ==================== API KEYS ====================
# GitHub credentials for auto-push
# IMPORTANT: Set these as environment variables or in a .env file
# Example: set GITHUB_TOKEN=your_token_here
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
GITHUB_USERNAME = os.environ.get("GITHUB_USERNAME", "amymike430-hub")
GITHUB_REPO = "AI-day"
GITHUB_URL = f"https://{GITHUB_TOKEN}@github.com/{GITHUB_USERNAME}/{GITHUB_REPO}.git"

# NewsAPI (optional, works without it)
NEWSAPI_KEY = os.environ.get("NEWSAPI_KEY", "")

# ==================== NEWS SOURCES ====================
# RSS Feed URLs
RSS_SOURCES = {
    "TechCrunch AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "The Verge AI": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    "MIT Technology Review": "https://www.technologyreview.com/feed/",
    "OpenAI Blog": "https://openai.com/blog/rss.xml",
    "Google AI Blog": "https://blog.google/technology/ai/rss/",
    "机器之心": "https://www.jiqizhixin.com/rss",
}

# Hacker News - top stories count
HN_TOP_STORIES_COUNT = 30
HN_AI_KEYWORDS = ["ai", "artificial intelligence", "machine learning", "deep learning",
                   "llm", "gpt", "chatgpt", "openai", "google ai", "meta ai",
                   "neural network", "transformer", "diffusion", "agent"]

# Reddit subreddits to monitor
REDDIT_SUBREDDITS = ["artificial", "MachineLearning", "singularity"]
REDDIT_POST_LIMIT = 15

# ArXiv categories for AI
ARXIV_CATEGORIES = ["cs.AI", "cs.CL", "cs.CV", "cs.LG", "cs.MA"]
ARXIV_MAX_RESULTS = 10

# NewsAPI query
NEWSAPI_QUERY = "artificial intelligence OR AI OR machine learning OR LLM"
NEWSAPI_PAGE_SIZE = 15

# Chinese sources (quantum bit - needs scraping)
QBITAI_URL = "https://www.qbitai.com/"

# ==================== CATEGORIES ====================
# Each category has: Chinese name, emoji, keywords for matching
CATEGORIES = {
    "LLM": {
        "name": "大语言模型",
        "emoji": "🧠",
        "keywords": [
            "llm", "large language model", "大语言模型", "大模型", "gpt", "chatgpt",
            "claude", "gemini", "llama", "mistral", "qwen", "通义", "文心", "deepseek",
            "对话模型", "chat", "对话", "token", "context window", "上下文",
            "fine-tune", "微调", "rlhf", "alignment", "对齐", "reasoning", "推理"
        ]
    },
    "Computer_Vision": {
        "name": "计算机视觉",
        "emoji": "👁️",
        "keywords": [
            "computer vision", "计算机视觉", "image", "图像", "video", "视频",
            "object detection", "目标检测", "segmentation", "分割", "recognition", "识别",
            "diffusion", "stable diffusion", "midjourney", "dall-e", "sora",
            "生成", "generate", "图像生成", "video generation", "视频生成",
            "3d", "点云", "point cloud", "nerf", "gaussian splatting"
        ]
    },
    "NLP": {
        "name": "自然语言处理",
        "emoji": "💬",
        "keywords": [
            "nlp", "natural language", "自然语言", "text", "文本",
            "translation", "翻译", "sentiment", "情感分析", "summarization", "摘要",
            "embedding", "向量", "vector", "semantic", "语义",
            "bert", "transformer", "attention", "tokenizer", "分词"
        ]
    },
    "AI_Agent": {
        "name": "AI Agent",
        "emoji": "🤖",
        "keywords": [
            "agent", "智能体", "autonomous", "自主", "tool use", "工具调用",
            "function calling", "mcp", "a2a", "multi-agent", "多智能体",
            "workflow", "工作流", "orchestration", "编排", "rag",
            "retrieval", "检索增强", "knowledge base", "知识库",
            "planning", "规划", "memory", "记忆"
        ]
    },
    "Robotics": {
        "name": "机器人技术",
        "emoji": "🦾",
        "keywords": [
            "robot", "机器人", "humanoid", "人形", "embodied", "具身智能",
            "manipulation", "操作", "locomotion", "运动", "drone", "无人机",
            "autonomous vehicle", "自动驾驶", "self-driving", "tesla",
            "figure", "boston dynamics", "宇树", "优必选"
        ]
    },
    "AI_Hardware": {
        "name": "AI芯片与硬件",
        "emoji": "⚡",
        "keywords": [
            "chip", "芯片", "gpu", "tpu", "npu", "hardware", "硬件",
            "nvidia", "英伟达", "amd", "intel", "qualcomm", "高通",
            "算力", "computing", "inference", "推理芯片", "training", "训练",
            "edge", "边缘计算", "asic", "fpga", "服务器"
        ]
    },
    "AI_Products": {
        "name": "AI应用与产品",
        "emoji": "🚀",
        "keywords": [
            "launch", "release", "发布", "产品", "product", "app", "应用",
            "startup", "创业", "公司", "company", "api", "platform", "平台",
            "saas", "enterprise", "企业", "consumer", "消费级",
            "copilot", "助手", "assistant", "tool", "工具"
        ]
    },
    "AI_Policy": {
        "name": "AI政策与伦理",
        "emoji": "⚖️",
        "keywords": [
            "regulation", "政策", "policy", "监管", "regulate", "法律", "law",
            "ethics", "伦理", "safety", "安全", "alignment", "对齐",
            "bias", "偏见", "fairness", "公平", "privacy", "隐私",
            "copyright", "版权", "intellectual property", "知识产权",
            "governance", "治理", "responsible ai", "负责任的ai"
        ]
    },
    "Research": {
        "name": "研究突破",
        "emoji": "🔬",
        "keywords": [
            "paper", "论文", "arxiv", "research", "研究", "breakthrough", "突破",
            "sota", "benchmark", "基准", "dataset", "数据集",
            "architecture", "架构", "algorithm", "算法", "training", "训练",
            "inference", "推理", "optimization", "优化", "loss", "损失",
            "convergence", "收敛", "scaling", "扩展"
        ]
    },
    "Industry": {
        "name": "行业动态",
        "emoji": "📊",
        "keywords": [
            "funding", "融资", "investment", "投资", "valuation", "估值",
            "acquisition", "收购", "merger", "合并", "partnership", "合作",
            "ipo", "上市", "revenue", "营收", "market", "市场",
            "layoff", "裁员", "hire", "招聘", "growth", "增长",
            "billion", "十亿", "million", "百万"
        ]
    }
}

# ==================== TRANSLATION ====================
# Source and target language
TRANSLATE_SRC = "en"
TRANSLATE_DST = "zh-cn"

# ==================== DEDUPLICATION ====================
# Similarity threshold for title deduplication (0-1, higher = stricter)
DEDUP_THRESHOLD = 0.75

# ==================== OUTPUT ====================
# Max news items per day
MAX_NEWS_PER_DAY = 25

# Summary max length (characters)
SUMMARY_MAX_LENGTH = 300

# Max items per category
MAX_ITEMS_PER_CATEGORY = 10

# ==================== SCHEDULE ====================
# Time to run daily (24h format)
SCHEDULE_HOUR = 13
SCHEDULE_MINUTE = 0

# ==================== LOGGING ====================
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
