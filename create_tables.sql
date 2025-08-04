-- 创建会员入会申请主表
CREATE TABLE t_membership_application (
    id SERIAL PRIMARY KEY,
    applicant_user_id INTEGER NOT NULL,
    applicant_user_name VARCHAR(255) NOT NULL,
    form_data JSON NOT NULL,
    attachment_id INTEGER,
    status VARCHAR(50) NOT NULL CHECK (status IN ('PROCESSING', 'RETURNED', 'APPROVED', 'REJECTED')),
    current_node_id INTEGER,
    return_source_node_id INTEGER,
    ctime DATE NOT NULL DEFAULT CURRENT_DATE,
    mtime DATE NOT NULL DEFAULT CURRENT_DATE
);
-- 表注释
COMMENT ON TABLE t_membership_application IS '会员入会申请主表';

-- 字段注释
COMMENT ON COLUMN t_membership_application.id IS '申请单ID';
COMMENT ON COLUMN t_membership_application.applicant_user_id IS '申请人ID';
COMMENT ON COLUMN t_membership_application.applicant_user_name IS '申请人姓名';
COMMENT ON COLUMN t_membership_application.form_data IS '申请表单内容（JSON格式）';
COMMENT ON COLUMN t_membership_application.attachment_id IS '关联附件ID';
COMMENT ON COLUMN t_membership_application.status IS '申请状态(PROCESSING,RETURNED,APPROVED,REJECTED)';
COMMENT ON COLUMN t_membership_application.current_node_id IS '当前审批节点ID';
COMMENT ON COLUMN t_membership_application.return_source_node_id IS '退回来源节点ID（仅当状态为RETURNED时有值）';
COMMENT ON COLUMN t_membership_application.ctime IS '创建日期';
COMMENT ON COLUMN t_membership_application.mtime IS '最后修改日期';

-- 创建申请附件表
CREATE TABLE t_application_attachments (
    id SERIAL PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    storage_path VARCHAR(500) NOT NULL,
    download_url VARCHAR(500) NOT NULL
);
-- 表注释
COMMENT ON TABLE t_application_attachments IS '入会申请附件表';

-- 字段注释
COMMENT ON COLUMN t_application_attachments.id IS '附件ID';
COMMENT ON COLUMN t_application_attachments.file_name IS '文件名';
COMMENT ON COLUMN t_application_attachments.storage_path IS '服务器存储路径';
COMMENT ON COLUMN t_application_attachments.download_url IS '文件下载链接';

-- 添加外键关系（可选）
ALTER TABLE t_membership_application
ADD CONSTRAINT fk_attachment
FOREIGN KEY (attachment_id)
REFERENCES t_application_attachments(id)
ON DELETE SET NULL;