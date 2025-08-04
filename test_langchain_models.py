import sys
import yaml
from langchain.prompts import PromptTemplate
from langchain_community.llms import OpenAI
import requests
from langchain.llms.base import LLM
from typing import Any, List, Optional
from pydantic import BaseModel

from llm_models import SiliconFlowLLM, SJTUGLM

def load_config(config_path: str = "config.yaml"):
    """加载配置文件"""
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    return config
def main():
    if len(sys.argv) < 2:
        print("Usage: python test_langchain_models.py <platform>")
        sys.exit(1)
    platform = sys.argv[1]

    # 加载配置
    config = load_config("config.yaml")

    # 从配置中获取siliconflow相关信息
    siliconflow_config = config.get("siliconflow", {})
    siliconflow_api_key = siliconflow_config.get("api_key")
    siliconflow_model_name = siliconflow_config.get("model_name")

    # 从配置中获取sjtu_glm相关信息
    sjtu_glm_config = config.get("sjtu_glm", {})
    sjtu_glm_api_key = sjtu_glm_config.get("api_key")
    sjtu_glm_model_name = sjtu_glm_config.get("model_name")
    
    if platform == "siliconflow":
        llm = SiliconFlowLLM(
            model=siliconflow_model_name,
            api_key=siliconflow_api_key
        )

    elif platform == "sjtu_glm":
        llm = SJTUGLM(
            model=sjtu_glm_model_name,
            api_key=sjtu_glm_api_key
        )
    else:
        print("Invalid platform")
        sys.exit(1)
    
    # 调用模型
    prompt = "Hello"
    print(f"Prompt: {prompt}")
    response = llm.invoke(prompt)
    print(f"Response: {response}")

if __name__ == "__main__":
    main()