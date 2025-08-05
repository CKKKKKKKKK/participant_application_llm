import os
import sys
from typing import Dict, Any
import psycopg2
from PyPDF2 import PdfReader
import requests
from langchain.llms.base import LLM
from langchain.prompts import PromptTemplate
from langchain_community.llms import OpenAI
import asyncio
import yaml

from llm_models import SiliconFlowLLM, SJTUGLM

class ApprovalWorkflow:
    def __init__(self, config_path: str = "config.yaml"):
        # 加载配置文件
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # 数据库连接配置
        db_config = self.config.get('database', {})
        self.db_config = {
            'host': db_config.get('host'),
            'database': db_config.get('database'),
            'user': db_config.get('user'),
            'password': db_config.get('password'),
            'port': db_config.get('port')
        }
        
        # API配置
        api_config = self.config.get('api', {})
        self.api_host = api_config.get('host')
        self.api_port = api_config.get('port')
        
        # 审批规则
        self.approval_rules = """
        审批规则：
        1. 如果申请材料中存在错别字、敏感词，需要指出
        2. 如果申请材料存在严重的逻辑问题，需要指出
        3. 申请材料中的代理结算会员必须存在于合法代理结算会员列表中，如果不存在，需要指出
        4. 如果申请材料中的任何信息不符合常理，需要指出
        5. 如果申请人存在申请失败的历史记录，需要指出该风险
        """

        self.legal_clearing_participants = [
            "国泰君安期货有限公司",
            "光大期货有限公司",
            "南华期货有限公司"
        ]
        
    def get_db_connection(self):
        """获取数据库连接"""
        return psycopg2.connect(**self.db_config)
    
    def get_application_by_id(self, application_id: str) -> Dict[str, Any]:
        """根据ID获取申请信息"""
        conn = self.get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT id, form_data, attachment_id FROM t_membership_application WHERE id = %s",
                    (application_id,)
                )
                result = cursor.fetchone()
                if result:
                    return {
                        'id': result[0],
                        'form_data': result[1],
                        'attachment_id': result[2]
                    }
                return None
        finally:
            conn.close()
            
    def get_attachment_storage_path(self, attachment_id: str) -> str:
        """根据附件ID获取存储路径"""
        conn = self.get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT storage_path FROM t_application_attachments WHERE id = %s",
                    (attachment_id,)
                )
                result = cursor.fetchone()
                if result:
                    return result[0]
                return None
        finally:
            conn.close()
            
    def extract_text_from_pdf(self, file_path: str) -> str:
        """从PDF文件中提取文本"""
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text
        except Exception as e:
            raise Exception(f"无法读取PDF文件: {str(e)}")
            
    def create_llm(self, platform: str = "Siliconflow") -> LLM:
        """创建大语言模型实例"""
        if platform == "Siliconflow":
            # 硅基流动平台配置
            siliconflow_config = self.config.get('siliconflow', {})
            self.siliconflow_api_key = siliconflow_config.get('api_key')
            self.siliconflow_model_name = siliconflow_config.get('model_name')

            return SiliconFlowLLM(
                model=self.siliconflow_model_name,
                api_key=self.siliconflow_api_key,
                temperature=0.1,
                max_tokens=1000
            )

        elif platform == "sjtu_glm":
            # 从配置中获取sjtu_glm相关信息
            sjtu_glm_config = self.config.get("sjtu_glm", {})
            self.sjtu_glm_api_key = sjtu_glm_config.get("api_key")
            self.sjtu_glm_model_name = sjtu_glm_config.get("model_name")

            return SJTUGLM(
                model=self.sjtu_glm_model_name,
                api_key=self.sjtu_glm_api_key,
                temperature=0.1,
                max_tokens=10000
            )

        else:
            print(f"Error platform: {platform}")
            sys.exit(1)
    def build_approval_prompt_simple(self, form_data: dict, pdf_text: str) -> str:
        template = f"""
        你是一个专业的中国金融期货交易所的审批员，
        现在有一个外部机构想要申请成为中国金融期货交易所的交易会员，
        请根据以下审批规则检查申请表单信息和该机构的公司资格证，并按照指定格式输出结果。

        合法代理结算会员列表:
        {self.legal_clearing_participants}

        审批规则：
        {self.approval_rules}

        申请表单信息：
        {form_data}

        公司资格证：
        {pdf_text}

        请严格按照以下JSON格式输出结果，不要添加其他内容：
        {{
            "approval_errors": ["错误1", "错误2", ...],
            "approval_suggestions": "建议内容"
        }}
        """
        
        # prompt = PromptTemplate.from_template(template)
        return template
        
    def process_application_simple(self, application_id: str) -> str:
        """处理申请审批流程"""
        # 1. 获取申请信息
        application = self.get_application_by_id(application_id)
        if not application:
            raise Exception(f"未找到ID为 {application_id} 的申请")
        print(f"Process: got application by id {application_id}")
            
        # 2. 获取附件存储路径
        attachment_id = application['attachment_id']
        storage_path = self.get_attachment_storage_path(attachment_id)
        if not storage_path:
            raise Exception(f"未找到附件ID为 {attachment_id} 的存储路径")
        print(f"Process: Got attachment storage path: {storage_path}")
            
        # 3. 提取PDF文本
        pdf_text = self.extract_text_from_pdf(storage_path)
        print(f"Process: extracted text from PDF: {pdf_text}")
        
        # 4. 调用大模型进行审批
        llm = self.create_llm("sjtu_glm")
        if llm is None:
            print("Failed to create llm")
            sys.exit(1)
        print("Process: created llm")

        prompt = self.build_approval_prompt_simple(application["form_data"], pdf_text)
        print(f"Process: built prompt: {prompt};")
        
        result = llm.invoke(prompt)
        print(f"result: {result}")
        return result

# API接口示例
from fastapi import FastAPI, HTTPException

app = FastAPI()
workflow = ApprovalWorkflow()

@app.post("/approval_simple/{application_id}")
async def approve_application_simple(application_id: str):
    try:
        result = workflow.process_application_simple(application_id)
        return {"application_id": application_id, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    # 示例用法
    # workflow = ApprovalWorkflow("config.yaml")
    # result = workflow.process_application("app_12345")
    # print(result)
    import uvicorn
    uvicorn.run(app, host=workflow.api_host, port=workflow.api_port)