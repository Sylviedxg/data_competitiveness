from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Text, DateTime, Enum, JSON,
    ForeignKey, UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


# ─── 0. 行业版本 ───

class IndustryProfile(Base):
    __tablename__ = "industry_profiles"

    id = Column(Integer, primary_key=True)
    code = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text, default="")
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ─── 1. 用户 ───

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="admin")
    is_active = Column(Boolean, default=True)
    failed_login_count = Column(Integer, default=0)
    locked_until = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ─── 2. 产品 ───

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    type = Column(String(10), nullable=False)  # 己方 / 竞品
    description = Column(Text, default="")
    industry_profile_id = Column(Integer, ForeignKey("industry_profiles.id"), nullable=False)
    is_system = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ─── 3. 一级维度 ───

class Dimension(Base):
    __tablename__ = "dimensions"

    id = Column(Integer, primary_key=True)
    code = Column(String(10), nullable=False)
    name = Column(String(50), nullable=False)
    description = Column(Text, default="")
    weight = Column(Float, nullable=False)
    industry_profile_id = Column(Integer, ForeignKey("industry_profiles.id"), nullable=False)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    sub_dimensions = relationship("SubDimension", back_populates="dimension", lazy="selectin")

    __table_args__ = (UniqueConstraint("code", "industry_profile_id"),)


# ─── 4. 二级维度 ───

class SubDimension(Base):
    __tablename__ = "sub_dimensions"

    id = Column(Integer, primary_key=True)
    dimension_id = Column(Integer, ForeignKey("dimensions.id"), nullable=False)
    code = Column(String(20), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text, default="")
    weight = Column(Float, nullable=False)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    dimension = relationship("Dimension", back_populates="sub_dimensions")
    indicators = relationship("Indicator", back_populates="sub_dimension", lazy="selectin")


# ─── 5. 三级指标 ───

class Indicator(Base):
    __tablename__ = "indicators"

    id = Column(Integer, primary_key=True)
    sub_dimension_id = Column(Integer, ForeignKey("sub_dimensions.id"), nullable=False)
    code = Column(String(20), nullable=False, unique=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, default="")
    direction = Column(String(10), nullable=False, default="正向")  # 正向 / 逆向
    weight = Column(Float, nullable=False)
    measurement_method = Column(Text, default="")
    owner = Column(String(50), default="")
    sort_order = Column(Integer, default=0)
    # 新增：归一化方式 A=绝对值归一化(有天花板) B=相对排名归一化(无天花板)
    normalization_method = Column(String(1), default="A")
    # 新增：天花板值(方式A使用)，如D1-1-1的天花板是23
    ceiling_value = Column(Float, nullable=True)
    # 新增：天花板单位说明，如"类"、"年"、"小时"
    ceiling_unit = Column(String(20), default="")
    # 新增：反向指标的基准值(用于反向计算)，如D3-2-1的72小时、D4-1-1的0.05
    reverse_base = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    sub_dimension = relationship("SubDimension", back_populates="indicators")
    baselines = relationship("IndicatorBaseline", back_populates="indicator", lazy="selectin")


# ─── 6. 基线配置 ───

class IndicatorBaseline(Base):
    __tablename__ = "indicator_baselines"

    id = Column(Integer, primary_key=True)
    indicator_id = Column(Integer, ForeignKey("indicators.id"), nullable=False)
    baseline_value = Column(Float, nullable=False)
    source_name = Column(String(200), default="")
    source_url = Column(String(500), default="")
    update_cycle = Column(String(20), default="年度")
    ceiling_value = Column(Float, nullable=True)
    dynamic_best_value = Column(Float, nullable=True)
    dynamic_best_product_name = Column(String(100), nullable=True)
    is_dynamic_best_active = Column(Boolean, default=False)
    version = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    indicator = relationship("Indicator", back_populates="baselines")


# ─── 7. 评估组 ───

class EvaluationGroup(Base):
    __tablename__ = "evaluation_groups"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    baseline_snapshot_id = Column(String(50), default="")
    is_default = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)
    industry_profile_id = Column(Integer, ForeignKey("industry_profiles.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    products = relationship("EvaluationGroupProduct", back_populates="group", lazy="selectin")


# ─── 8. 评估组-产品关联 ───

class EvaluationGroupProduct(Base):
    __tablename__ = "evaluation_group_products"

    id = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey("evaluation_groups.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)

    group = relationship("EvaluationGroup", back_populates="products")

    __table_args__ = (UniqueConstraint("group_id", "product_id"),)


# ─── 9. 实测值 ───

class MeasuredValue(Base):
    __tablename__ = "measured_values"

    id = Column(Integer, primary_key=True)
    evaluation_group_id = Column(Integer, ForeignKey("evaluation_groups.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    indicator_id = Column(Integer, ForeignKey("indicators.id"), nullable=False)
    measured_value = Column(Float, nullable=True)
    data_status = Column(String(20), default="pending")
    unavailable_reason = Column(Text, nullable=True)
    collected_at = Column(DateTime, nullable=True)
    collector = Column(String(20), default="手动")
    note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (UniqueConstraint("evaluation_group_id", "product_id", "indicator_id"),)


# ─── 10. 实测值历史 ───

class MeasuredValueHistory(Base):
    __tablename__ = "measured_value_history"

    id = Column(Integer, primary_key=True)
    measured_value_id = Column(Integer, ForeignKey("measured_values.id"), nullable=False)
    old_value = Column(Float, nullable=True)
    new_value = Column(Float, nullable=True)
    old_status = Column(String(20), nullable=True)
    new_status = Column(String(20), nullable=True)
    changed_by = Column(String(50), default="")
    changed_at = Column(DateTime, default=datetime.utcnow)


# ─── 11. 实体类型 ───

class EntityType(Base):
    __tablename__ = "entity_types"

    id = Column(Integer, primary_key=True)
    code = Column(String(20), nullable=False)
    name = Column(String(100), nullable=False)
    domain = Column(String(50), nullable=False)
    priority = Column(String(10), default="P0")
    industry_profile_id = Column(Integer, ForeignKey("industry_profiles.id"), nullable=False)
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    attributes = relationship("EntityAttribute", back_populates="entity_type", lazy="selectin")

    __table_args__ = (UniqueConstraint("code", "industry_profile_id"),)


# ─── 12. 实体属性 ───

class EntityAttribute(Base):
    __tablename__ = "entity_attributes"

    id = Column(Integer, primary_key=True)
    entity_type_id = Column(Integer, ForeignKey("entity_types.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    data_type = Column(String(50), default="string")
    category = Column(String(50), default="固有属性")
    created_at = Column(DateTime, default=datetime.utcnow)

    entity_type = relationship("EntityType", back_populates="attributes")


# ─── 13. 实体关系 ───

class EntityRelation(Base):
    __tablename__ = "entity_relations"

    id = Column(Integer, primary_key=True)
    source_entity_type_id = Column(Integer, ForeignKey("entity_types.id"), nullable=False)
    target_entity_type_id = Column(Integer, ForeignKey("entity_types.id"), nullable=False)
    relation_name = Column(String(100), nullable=False)
    direction = Column(String(10), default="单向")


# ─── 14. 实体-指标映射 ───

class EntityIndicatorMap(Base):
    __tablename__ = "entity_indicator_map"

    id = Column(Integer, primary_key=True)
    entity_type_id = Column(Integer, ForeignKey("entity_types.id"), nullable=False)
    indicator_id = Column(Integer, ForeignKey("indicators.id"), nullable=False)

    __table_args__ = (UniqueConstraint("entity_type_id", "indicator_id"),)


# ─── 15. 数据源 ───

class DataSource(Base):
    __tablename__ = "datasources"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    url = Column(String(500), default="")
    entity_type_id = Column(Integer, ForeignKey("entity_types.id"), nullable=True)
    source_type = Column(String(30), default="公开免费")
    geo_coverage = Column(Text, default="")
    access_status = Column(String(20), default="待接入")
    update_frequency = Column(String(20), default="不定期")
    history_depth = Column(Text, default="")
    business_value_rating = Column(Integer, default=3)
    quality_rating = Column(Integer, default=3)
    commercial_cost = Column(String(10), default="免费")
    replaceability = Column(String(10), default="中")
    industry_profile_id = Column(Integer, ForeignKey("industry_profiles.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ─── 16. 数据源-指标映射 ───

class DataSourceIndicatorMap(Base):
    __tablename__ = "datasource_indicator_map"

    id = Column(Integer, primary_key=True)
    datasource_id = Column(Integer, ForeignKey("datasources.id", ondelete="CASCADE"), nullable=False)
    indicator_id = Column(Integer, ForeignKey("indicators.id"), nullable=False)

    __table_args__ = (UniqueConstraint("datasource_id", "indicator_id"),)


# ─── 17. D7 访谈期次 ───

class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    interview_date = Column(String(20), nullable=False)
    evaluation_group_id = Column(Integer, ForeignKey("evaluation_groups.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    scores = relationship("InterviewScore", back_populates="session", lazy="selectin")


# ─── 18. D7 打分记录 ───

class InterviewScore(Base):
    __tablename__ = "interview_scores"

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("interview_sessions.id", ondelete="CASCADE"), nullable=False)
    respondent_name = Column(String(50), nullable=False)
    respondent_role = Column(String(50), default="")
    d7_1 = Column(Integer, nullable=False)
    d7_2 = Column(Integer, nullable=False)
    d7_3 = Column(Integer, nullable=False)
    d7_4 = Column(Integer, nullable=False)
    d7_5 = Column(Integer, nullable=False)

    session = relationship("InterviewSession", back_populates="scores")


# ─── 19. Agent 采集任务 ───

class AgentTask(Base):
    __tablename__ = "agent_tasks"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    entity_type_id = Column(Integer, ForeignKey("entity_types.id"), nullable=True)
    attribute_id = Column(Integer, nullable=True)
    datasource_id = Column(Integer, ForeignKey("datasources.id"), nullable=True)
    agent_type = Column(String(30), nullable=False)
    frequency = Column(String(30), default="日更")
    trigger_mode = Column(String(10), default="手动")
    status = Column(String(10), default="启用")
    industry_profile_id = Column(Integer, ForeignKey("industry_profiles.id"), nullable=False)
    last_run_at = Column(DateTime, nullable=True)
    last_status = Column(String(10), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ─── 20. 数据映射规则 ───

class DataMappingRule(Base):
    __tablename__ = "data_mapping_rules"

    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey("agent_tasks.id", ondelete="CASCADE"), nullable=False)
    source_field = Column(String(200), nullable=False)
    target_indicator_id = Column(Integer, ForeignKey("indicators.id"), nullable=False)
    transform_rule = Column(Text, default="")


# ─── 21. Agent 日志 ───

class AgentLog(Base):
    __tablename__ = "agent_logs"

    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey("agent_tasks.id"), nullable=False)
    run_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(10), nullable=False)
    raw_result = Column(JSON, nullable=True)
    processed_value = Column(Float, nullable=True)
    written_value = Column(Float, nullable=True)
    error_message = Column(Text, nullable=True)
    records_collected = Column(Integer, default=0)
    duration_ms = Column(Integer, default=0)


# ─── 22. 变更日志 ───

class ChangeLog(Base):
    __tablename__ = "change_logs"

    id = Column(Integer, primary_key=True)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=False)
    action = Column(String(20), nullable=False)
    diff = Column(JSON, nullable=True)
    operator = Column(String(50), default="")
    created_at = Column(DateTime, default=datetime.utcnow)


# ─── 23. AI 数据源评估 ───

class AiDatasourceAssessment(Base):
    __tablename__ = "ai_datasource_assessments"

    id = Column(Integer, primary_key=True)
    source_url = Column(String(500), default="")
    source_description = Column(Text, default="")
    uploaded_file_path = Column(String(500), nullable=True)
    status = Column(String(20), default="pending")
    suggested_name = Column(String(200), default="")
    covered_entity_types = Column(JSON, default=list)
    covered_indicator_codes = Column(JSON, default=list)
    expected_value_range = Column(String(100), default="")
    commercial_cost = Column(String(10), default="免费")
    technical_difficulty = Column(String(10), default="低")
    estimated_index_boost = Column(Float, default=0.0)
    recommended_priority = Column(String(10), default="中")
    recommended_reason = Column(Text, default="")
    update_frequency = Column(String(20), default="不定期")
    quality_rating = Column(Integer, default=3)
    is_written_to_registry = Column(Boolean, default=False)
    written_datasource_id = Column(Integer, ForeignKey("datasources.id"), nullable=True)
    assessed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    assessed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# ─── 24. 推演快照 ───

class SimulationSnapshot(Base):
    __tablename__ = "simulation_snapshots"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    evaluation_group_id = Column(Integer, ForeignKey("evaluation_groups.id"), nullable=False)
    adjustments = Column(JSON, default=dict)
    original_overall = Column(Float, default=0.0)
    simulated_overall = Column(Float, default=0.0)
    note = Column(Text, default="")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
