import yaml
import psycopg2
from pathlib import Path

# 读取配置文件
config_path = Path(__file__).parent / "config.yaml"
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

# 获取数据库配置
db_config = config['database']

# 连接数据库并执行查询
try:
    # 建立数据库连接
    conn = psycopg2.connect(
        host=db_config['host'],
        database=db_config['database'],
        user=db_config['user'],
        password=db_config['password'],
        port=db_config['port']
    )
    
    # 创建游标对象
    cur = conn.cursor()
    
    # 执行查询
    cur.execute("select id, attachment_id from t_membership_application")
    # cur.execute("select * from t_membership_application")
    
    # 获取查询结果
    results = cur.fetchall()
    
    # 打印结果
    for row in results:
        print(f"id: {row[0]}, attachment_id: {row[1]}")
    
    # 关闭游标和连接
    cur.close()
    conn.close()
    
except Exception as e:
    print(f"数据库操作出错: {e}")