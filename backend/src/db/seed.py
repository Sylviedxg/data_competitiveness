import random
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext

from src.db.models import (
    IndustryProfile, User, Product, Dimension, SubDimension,
    Indicator, IndicatorBaseline, EntityType, EntityAttribute,
    EntityRelation, EntityIndicatorMap, EvaluationGroup, EvaluationGroupProduct,
    MeasuredValue,
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def seed_data(session: AsyncSession):
    result = await session.execute(select(IndustryProfile).limit(1))
    if result.scalar_one_or_none():
        return

    # ── 行业版本 ──
    profile = IndustryProfile(code="MILITARY", name="军工情报版", description="民航/海事数据竞争力评估", is_active=True, is_default=True)
    session.add(profile)
    await session.flush()

    # ── 管理员 ──
    admin = User(username="admin", password_hash=pwd_context.hash("admin123"), role="admin")
    session.add(admin)

    # ── 产品 ──
    p_jq = Product(name="旌旗", type="己方", description="己方数据情报产品", industry_profile_id=profile.id, is_system=True)
    p_fa = Product(name="FlightAware", type="竞品", description="全球航空数据平台", industry_profile_id=profile.id)
    p_rb = Product(name="RadarBox", type="竞品", description="航空追踪数据竞品", industry_profile_id=profile.id)
    session.add_all([p_jq, p_fa, p_rb])

    # ── 一级维度 D1-D6 ──
    dims_data = [
        ("D1", "数据覆盖度", "D1 要回答的问题是：我们的数据，能覆盖多大的世界？", 0.20, 1),
        ("D2", "数据丰富度", "D2 要回答的问题是：对于已经覆盖的目标，我们知道多少？", 0.20, 2),
        ("D3", "数据时效性", "D3 要回答的问题是：我们的数据，有多新？", 0.20, 3),
        ("D4", "数据准确性", "D4 要回答的问题是：我们的数据，有多对？", 0.15, 4),
        ("D5", "数据一致性", "D5 要回答的问题是：同一份数据，在不同地方看，是同一个答案吗？", 0.10, 5),
        ("D6", "数据可信度", "D6 要回答的问题是：这条数据，是从哪来的，来源本身可不可信？", 0.15, 6),
    ]
    dims = {}
    for code, name, description, weight, order in dims_data:
        d = Dimension(code=code, name=name, description=description, weight=weight, industry_profile_id=profile.id, sort_order=order)
        session.add(d)
        await session.flush()
        dims[code] = d

    # ── 二级维度定义 ──
    sub_dims_data = [
        # D1 数据覆盖度
        ("D1", "D1-1", "实体类型覆盖", "军事实体类型覆盖率、金融实体类型覆盖率、地缘政治实体类型覆盖率", 0.25, 1),
        ("D1", "D1-2", "地理空间覆盖", "热点区域覆盖率、全球基础覆盖密度", 0.25, 2),
        ("D1", "D1-3", "时间跨度覆盖", "历史数据可回溯深度、关键事件历史完整性", 0.25, 3),
        ("D1", "D1-4", "实体数据规模", "军事实体记录总量、分实体类型记录密度", 0.25, 4),
        # D2 数据丰富度
        ("D2", "D2-1", "属性完整性", "核心属性填充率、扩展属性填充率、属性值精度", 0.25, 1),
        ("D2", "D2-2", "关系深度", "实体间关系链路层数、关键关系类型覆盖率、关系强度标注完整性", 0.25, 2),
        ("D2", "D2-3", "信息来源多元性", "单实体平均数据源数量、来源类型多样性、跨域信息融合度、商业深度数据覆盖率", 0.25, 3),
        ("D2", "D2-4", "隐匿目标感知能力", "信号中断检测率、暗目标发现率、信号伪造识别率", 0.25, 4),
        # D3 数据时效性
        ("D3", "D3-1", "数据更新频率", "高频实体更新率、低频实体更新率、更新频率与事件节奏匹配度", 0.30, 1),
        ("D3", "D3-2", "数据延迟程度", "平均入库延迟、关键事件响应延迟、历史数据补录及时性", 0.30, 2),
        ("D3", "D3-3", "时效覆盖均衡性", "跨域时效差异度、冷热实体时效差异", 0.20, 3),
        ("D3", "D3-4", "数据增量规模", "日均新增记录量、增量覆盖均衡性", 0.20, 4),
        # D4 数据准确性
        ("D4", "D4-1", "事实准确性", "已知错误率、关键字段准确率、实体身份准确率", 0.40, 1),
        ("D4", "D4-2", "结构准确性", "格式合规率、单位一致性、异常值比例", 0.30, 2),
        ("D4", "D4-3", "交叉验证通过率", "多源一致率、逻辑自洽率", 0.30, 3),
        # D5 数据一致性
        ("D5", "D5-1", "跨系统一致性", "多存储副本一致率、实时与历史快照一致率、跨数据域一致率", 0.40, 1),
        ("D5", "D5-2", "时间维度一致性", "历史记录无冲突率、变更记录完整率", 0.30, 2),
        ("D5", "D5-3", "语义一致性", "实体命名规范一致率、分类标签一致率、关系定义一致率", 0.30, 3),
        # D6 数据可信度
        ("D6", "D6-1", "来源权威性", "权威源覆盖率、来源可信等级分布、独家来源比例", 0.35, 1),
        ("D6", "D6-2", "溯源透明度", "数据溯源完整率、采集链路可审计率、推导数据标注率", 0.35, 2),
        ("D6", "D6-3", "来源健康度", "数据源可用率、来源失效风险度、来源可替代性、数据源接入总数", 0.30, 3),
    ]
    sub_dims = {}
    for dim_code, code, name, desc, weight, order in sub_dims_data:
        sd = SubDimension(dimension_id=dims[dim_code].id, code=code, name=name, description=desc, weight=weight, sort_order=order)
        session.add(sd)
        await session.flush()
        sub_dims[code] = sd

    # ── 三级指标定义 ──
    # 格式: (二级编码, 指标编码, 名称, 描述, 度量方式(原始值定义), 方向, 权重, 排序, 归一化方式, 天花板值, 天花板单位, 反向基准值)
    # 归一化方式: A=绝对值归一化(有天花板), B=相对排名归一化(无天花板)
    indicators_data = [
        # D1-1 实体类型覆盖
        ("D1-1", "D1-1-1", "军事实体类型覆盖率", "军舰/部队/武器/基地等关键类型的纳入比例", "已纳入的军事实体类型数 ÷ 标准军事实体类型总数(23类)", "正向", 0.40, 1, "A", 23, "类", None),
        ("D1-1", "D1-1-2", "金融实体类型覆盖率", "机构/人物/资产/交易等类型的纳入比例", "已纳入的金融实体类型数 ÷ 标准金融实体类型总数", "正向", 0.30, 2, "A", None, "类", None),
        ("D1-1", "D1-1-3", "地缘政治实体类型覆盖率", "政府/组织/条约/事件等类型的纳入比例", "已纳入的地缘政治实体类型数 ÷ 标准地缘政治实体类型总数", "正向", 0.30, 3, "A", None, "类", None),
        # D1-2 地理空间覆盖
        ("D1-2", "D1-2-1", "热点区域覆盖率", "当前重点关注区域有数据的比例", "有数据覆盖的热点区域数 ÷ 定义的热点区域总数", "正向", 0.60, 1, "A", 100, "%", None),
        ("D1-2", "D1-2-2", "全球基础覆盖密度", "非热点区域的基线覆盖水平", "有数据覆盖的国家/地区数 ÷ 全球国家/地区总数(约180个)", "正向", 0.40, 2, "A", 180, "国家", None),
        # D1-3 时间跨度覆盖
        ("D1-3", "D1-3-1", "历史数据可回溯深度", "最远能追溯多久", "系统中最早数据记录距今的年数", "正向", 0.50, 1, "A", 20, "年", None),
        ("D1-3", "D1-3-2", "关键事件历史完整性", "重要事件的历史链条有没有断层", "有完整历史链条的关键事件数 ÷ 关键事件总数", "正向", 0.50, 2, "A", 95, "%", None),
        # D1-4 实体数据规模
        ("D1-4", "D1-4-1", "军事实体记录总量", "系统中所有军事类实体的有效记录总条数", "军事类实体的有效记录总数(排除空壳记录)", "正向", 0.50, 1, "B", None, "条", None),
        ("D1-4", "D1-4-2", "分实体类型记录密度", "暴露木桶短板", "已覆盖实体类型中记录数最少的类型的记录数", "正向", 0.50, 2, "B", None, "条", None),
        # D2-1 属性完整性
        ("D2-1", "D2-1-1", "核心属性填充率", "必填字段的实际填充比例", "已填充的核心属性字段数 ÷ 应填充的核心属性字段总数", "正向", 0.40, 1, "A", 100, "%", None),
        ("D2-1", "D2-1-2", "扩展属性填充率", "非必填但高价值字段的覆盖情况", "已填充的扩展属性字段数 ÷ 扩展属性字段总数", "正向", 0.30, 2, "B", None, "%", None),
        ("D2-1", "D2-1-3", "属性值精度", "数值/分类是否足够精细", "达到精度要求的属性值数 ÷ 应检查的属性值总数", "正向", 0.30, 3, "B", None, "%", None),
        # D2-2 关系深度
        ("D2-2", "D2-2-1", "实体间关系链路层数", "能追溯几跳关系", "系统支持的最大关系链路跳数", "正向", 0.35, 1, "A", 5, "跳", None),
        ("D2-2", "D2-2-2", "关键关系类型覆盖率", "所有定义的关系类型中实际有数据的比例", "有数据的关系类型数 ÷ 定义的关系类型总数", "正向", 0.35, 2, "A", 100, "%", None),
        ("D2-2", "D2-2-3", "关系强度标注完整性", "关系有没有权重/置信度/类型细分", "有强度标注的关系数 ÷ 关系总数", "正向", 0.30, 3, "A", 100, "%", None),
        # D2-3 信息来源多元性
        ("D2-3", "D2-3-1", "单实体平均数据源数量", "同一实体被几个来源覆盖", "Σ(各实体的数据源数) ÷ 实体总数", "正向", 0.25, 1, "B", None, "个", None),
        ("D2-3", "D2-3-2", "来源类型多样性", "公开/商业/内部/合作类型分布是否均衡", "实际覆盖的来源类型数(公开/商业/内部/合作)", "正向", 0.25, 2, "A", 4, "类", None),
        ("D2-3", "D2-3-3", "跨域信息融合度", "同一实体在多个域都有信息的比例", "跨域覆盖的实体数 ÷ 实体总数", "正向", 0.25, 3, "A", 100, "%", None),
        ("D2-3", "D2-3-4", "商业深度数据覆盖率", "付费/独家数据源覆盖的实体比例", "商业数据源覆盖的实体数 ÷ 实体总数", "正向", 0.25, 4, "B", None, "%", None),
        # D2-4 隐匿目标感知能力
        ("D2-4", "D2-4-1", "信号中断检测率", "发现信号中断目标的能力", "检测到信号中断的目标数 ÷ 全量跟踪目标数", "正向", 0.35, 1, "A", 100, "%", None),
        ("D2-4", "D2-4-2", "暗目标发现率", "发现无主动信号目标的能力", "通过非信号手段发现的目标数 ÷ 已知总目标数", "正向", 0.35, 2, "B", None, "%", None),
        ("D2-4", "D2-4-3", "信号伪造识别率", "识别信号伪造的能力", "标记为疑似伪造的目标数 ÷ 信号异常目标总数", "正向", 0.30, 3, "A", 100, "%", None),
        # D3-1 数据更新频率
        ("D3-1", "D3-1-1", "高频实体更新率", "需要实时/日更的实体类型实际达标比例", "达标的高频实体类型数 ÷ 应达标的高频实体类型总数", "正向", 0.40, 1, "A", 100, "%", None),
        ("D3-1", "D3-1-2", "低频实体更新率", "周更/月更级别的实体类型实际达标比例", "达标的低频实体类型数 ÷ 应达标的低频实体类型总数", "正向", 0.30, 2, "A", 100, "%", None),
        ("D3-1", "D3-1-3", "更新频率与事件节奏匹配度", "热点事件期间能否自动提升采集频率", "事件期间频率提升的实体类型数 ÷ 应提升的实体类型总数", "正向", 0.30, 3, "B", None, "%", None),
        # D3-2 数据延迟程度 (反向指标)
        ("D3-2", "D3-2-1", "平均入库延迟", "事件发生到数据可用的平均时间", "Σ(各记录的入库延迟) ÷ 记录总数，单位:小时", "逆向", 0.40, 1, "A", 0, "小时", 72),
        ("D3-2", "D3-2-2", "关键事件响应延迟", "重大事件的首次数据入库时间", "Σ(各重大事件的首条数据入库时间) ÷ 重大事件总数，单位:小时", "逆向", 0.35, 2, "A", 0, "小时", 24),
        ("D3-2", "D3-2-3", "历史数据补录及时性", "发现数据缺口后的补全速度", "Σ(各缺口记录的补录周期) ÷ 缺口记录总数，单位:天", "逆向", 0.25, 3, "B", None, "天", None),
        # D3-3 时效覆盖均衡性 (反向指标)
        ("D3-3", "D3-3-1", "跨域时效差异度", "军事/金融/地缘三域之间更新频率的方差", "三域平均延迟的标准差，单位:小时", "逆向", 0.50, 1, "A", 0, "小时", 24),
        ("D3-3", "D3-3-2", "冷热实体时效差异", "高关注实体vs低关注实体的时效落差", "冷实体平均延迟 - 热实体平均延迟，单位:小时", "逆向", 0.50, 2, "B", None, "小时", None),
        # D3-4 数据增量规模
        ("D3-4", "D3-4-1", "日均新增记录量", "30天滚动窗口内每日新增有效记录数的均值", "Σ(30天内每日新增有效记录数) ÷ 30", "正向", 0.50, 1, "B", None, "条", None),
        ("D3-4", "D3-4-2", "增量覆盖均衡性", "增量分布是否均衡", "有新增记录的实体类型数 ÷ 已覆盖实体类型总数", "正向", 0.50, 2, "B", None, "%", None),
        # D4-1 事实准确性
        ("D4-1", "D4-1-1", "已知错误率", "被人工或系统标记为错误的数据比例", "标记为错误的记录数 ÷ 全量记录总数", "逆向", 0.35, 1, "A", 0, "%", 0.05),
        ("D4-1", "D4-1-2", "关键字段准确率", "对决策影响大的核心字段的准确程度", "与权威来源一致的抽样关键字段数 ÷ 抽样关键字段总数", "正向", 0.35, 2, "A", 100, "%", None),
        ("D4-1", "D4-1-3", "实体身份准确率", "实体识别/消歧的正确率", "识别消歧正确的抽样实体数 ÷ 抽样实体总数", "正向", 0.30, 3, "A", 100, "%", None),
        # D4-2 结构准确性
        ("D4-2", "D4-2-1", "格式合规率", "日期/坐标/枚举值等字段的格式正确比例", "格式合规的字段数 ÷ 应检查字段总数", "正向", 0.40, 1, "A", 100, "%", None),
        ("D4-2", "D4-2-2", "单位一致性", "同类数据的度量单位是否统一", "单位统一的数值字段数 ÷ 应检查数值字段总数", "正向", 0.30, 2, "A", 100, "%", None),
        ("D4-2", "D4-2-3", "异常值比例", "明显超出合理范围的数值占比", "超出合理范围的数值字段数 ÷ 全量数值字段总数", "逆向", 0.30, 3, "A", 0, "%", 0.05),
        # D4-3 交叉验证通过率
        ("D4-3", "D4-3-1", "多源一致率", "同一字段在不同数据源之间吻合的比例", "多源一致的抽样字段数 ÷ 有多源覆盖的抽样字段总数", "正向", 0.50, 1, "A", 100, "%", None),
        ("D4-3", "D4-3-2", "逻辑自洽率", "同一实体内部字段之间无逻辑矛盾的比例", "通过逻辑规则检查的记录数 ÷ 参与检查的记录总数", "正向", 0.50, 2, "A", 100, "%", None),
        # D5-1 跨系统一致性
        ("D5-1", "D5-1-1", "多存储副本一致率", "同一数据在不同库/缓存/索引中的一致程度", "跨存储完全一致的抽样记录数 ÷ 抽样记录总数", "正向", 0.35, 1, "A", 100, "%", None),
        ("D5-1", "D5-1-2", "实时与历史快照一致率", "当前数据和历史版本之间的变更是否有据可查", "一致或有合法变更记录的抽样记录数 ÷ 抽样记录总数", "正向", 0.35, 2, "A", 100, "%", None),
        ("D5-1", "D5-1-3", "跨数据域一致率", "同一实体在不同域中基础属性是否一致", "跨域基础属性一致的实体数 ÷ 跨域实体总数", "正向", 0.30, 3, "A", 100, "%", None),
        # D5-2 时间维度一致性
        ("D5-2", "D5-2-1", "历史记录无冲突率", "同一实体的时序数据有没有逻辑矛盾", "时序无冲突的抽样实体数 ÷ 抽样实体总数", "正向", 0.50, 1, "A", 100, "%", None),
        ("D5-2", "D5-2-2", "变更记录完整率", "实体属性变化时有没有完整的变更链条", "有完整变更日志的变更记录数 ÷ 发生变更的记录总数", "正向", 0.50, 2, "A", 100, "%", None),
        # D5-3 语义一致性
        ("D5-3", "D5-3-1", "实体命名规范一致率", "同一实体在不同来源的名称是否归一化处理", "命名符合规范的实体数 ÷ 实体总数", "正向", 0.35, 1, "A", 100, "%", None),
        ("D5-3", "D5-3-2", "分类标签一致率", "同类实体使用的标签/类型定义是否统一", "分类标签合规的实体数 ÷ 实体总数", "正向", 0.35, 2, "A", 100, "%", None),
        ("D5-3", "D5-3-3", "关系定义一致率", "相同类型的关系定义和方向是否一致", "关系定义合规的记录数 ÷ 关系记录总数", "正向", 0.30, 3, "A", 100, "%", None),
        # D6-1 来源权威性
        ("D6-1", "D6-1-1", "权威源覆盖率", "来自官方/一手/高可信来源的数据比例", "来自高可信来源的记录数 ÷ 全量记录总数", "正向", 0.35, 1, "A", 100, "%", None),
        ("D6-1", "D6-1-2", "来源可信等级分布", "高/中/低可信来源在整体数据中的占比结构", "(1.0×N高 + 0.6×N中 + 0.2×N低) ÷ (N高+N中+N低)", "正向", 0.35, 2, "A", 100, "%", None),
        ("D6-1", "D6-1-3", "独家来源比例", "仅旌旗拥有、竞品无法获取的来源占比", "独家来源覆盖的实体数 ÷ 实体总数", "正向", 0.30, 3, "B", None, "%", None),
        # D6-2 溯源透明度
        ("D6-2", "D6-2-1", "数据溯源完整率", "每条数据都能追溯到具体来源的比例", "可追溯到具体来源的记录数 ÷ 全量记录总数", "正向", 0.35, 1, "A", 100, "%", None),
        ("D6-2", "D6-2-2", "采集链路可审计率", "从原始数据到入库的处理过程是否有完整日志", "有完整处理日志的采集任务数 ÷ 采集任务总数", "正向", 0.35, 2, "A", 100, "%", None),
        ("D6-2", "D6-2-3", "推导数据标注率", "由计算/推理得出的数据是否有明确标注", "有推导标注的推导类记录数 ÷ 推导类记录总数", "正向", 0.30, 3, "A", 100, "%", None),
        # D6-3 来源健康度
        ("D6-3", "D6-3-1", "数据源可用率", "在统计周期内正常可访问的时间比例", "Σ(各数据源正常可访问时长÷统计周期) ÷ 数据源总数", "正向", 0.25, 1, "A", 100, "%", None),
        ("D6-3", "D6-3-2", "来源失效风险度", "来源随时可能断供的风险", "高风险来源覆盖的实体数 ÷ 实体总数", "逆向", 0.25, 2, "A", 0, "%", 0.30),
        ("D6-3", "D6-3-3", "来源可替代性", "当某个来源失效时，有无备用来源可以覆盖", "有替代来源的数据源数 ÷ 已接入数据源总数", "正向", 0.25, 3, "A", 100, "%", None),
        ("D6-3", "D6-3-4", "数据源接入总数", "系统中接入状态为已接入的数据源总数", "已接入数据源的数量", "正向", 0.25, 4, "B", None, "个", None),
    ]

    for sub_code, code, name, desc, measurement, direction, weight, order, norm_method, ceiling, ceiling_unit, reverse_base in indicators_data:
        ind = Indicator(
            sub_dimension_id=sub_dims[sub_code].id, code=code, name=name, description=desc,
            direction=direction, weight=weight, measurement_method=measurement, owner="", sort_order=order,
            normalization_method=norm_method, ceiling_value=ceiling, ceiling_unit=ceiling_unit, reverse_base=reverse_base,
        )
        session.add(ind)
        await session.flush()

        # 根据指标类型设置合理的基线值（行业平均水平）
        if ind.normalization_method == "A" and ceiling:
            # 方式A：基线值设为天花板的60%（行业平均水平）
            if ind.direction == "正向":
                bl_value = ceiling * 0.60
            else:
                # 逆向指标：基线值设为反向基准的40%
                bl_value = (reverse_base or ceiling) * 0.40
        else:
            # 方式B：基线值设为50（中等水平）
            bl_value = 50.0
        
        bl = IndicatorBaseline(
            indicator_id=ind.id, baseline_value=round(bl_value, 2), source_name="行业平均（m）",
            source_url="", ceiling_value=ceiling if ceiling else 100,
            dynamic_best_value=None, dynamic_best_product_name=None,
            is_dynamic_best_active=False,
            version="BL-2026-01-001",
        )
        session.add(bl)

    # ── P0 实体类型 ──
    entities_data = [
        ("ENT-001", "飞机", "航空域", "P0"),
        ("ENT-002", "船舶", "海事域", "P0"),
        ("ENT-003", "机场", "航空域", "P0"),
        ("ENT-004", "港口", "海事域", "P0"),
        ("ENT-005", "航空公司", "航空域", "P0"),
    ]
    entity_objs = {}
    for code, name, domain, priority in entities_data:
        e = EntityType(code=code, name=name, domain=domain, priority=priority, industry_profile_id=profile.id)
        session.add(e)
        await session.flush()
        entity_objs[name] = e

    # 飞机属性（按 Tab 分组）
    aircraft_attrs = {
        "实体档案": ["飞机ID", "ICAO 24位标识符", "注册号", "中文名称", "英文名称", "机型代码", "飞机类型", "所属国家", "航空公司/所属部队", "是否军用", "敌我属性", "简要描述"],
        "技术画像": ["翼展", "长度", "高度", "最大起飞重量", "最大航速", "航程", "升限", "搭载武器/传感器列表", "动力系统", "载员/载货能力"],
        "时空轨迹": ["当前实时位置(ADS-B)", "常驻基地/机场", "活动区域"],
        "关联网络": ["隶属部队/航空公司", "常驻军用机场", "搭载雷达/通信/电子战系统", "参与编队/任务"],
        "生命历程": ["首飞时间", "服役时间", "重大改装记录", "转隶/易主记录", "事故/损毁记录", "退役时间"],
        "情报动态": ["异常飞行活动记录", "特殊任务情报", "动态部署变化", "ADS-B信号中断异常"],
    }
    for category, attrs in aircraft_attrs.items():
        for attr_name in attrs:
            session.add(EntityAttribute(entity_type_id=entity_objs["飞机"].id, name=attr_name, category=category))

    # 船舶属性（按 Tab 分组）
    ship_attrs = {
        "实体档案": ["船舶编号", "MMSI", "IMO", "呼号", "中文名称", "英文名称", "船籍港", "所属国家", "AIS船舶类型", "舰船类别", "所有者", "敌我属性", "简要描述"],
        "技术画像": ["长度", "宽度", "高度", "总吨位", "总载重吨", "最大航速", "续航力", "动力系统", "武器配置", "搭载传感器", "舰员编制", "建造年份"],
        "时空轨迹": ["当前实时位置(AIS)", "常驻港口", "活动海域"],
        "关联网络": ["隶属部队/舰队", "常驻港口", "搭载雷达/通信/武器系统", "所属编队/战斗群"],
        "生命历程": ["下水时间", "服役时间", "重大改装/升级记录", "转隶记录", "战损记录", "退役/报废时间"],
        "情报动态": ["异常航行动态", "港口异常集结", "海上对抗记录", "改装动态情报"],
    }

    for category, attrs in ship_attrs.items():
        for attr_name in attrs:
            session.add(EntityAttribute(entity_type_id=entity_objs["船舶"].id, name=attr_name, category=category))

    # 实体关系
    session.add(EntityRelation(source_entity_type_id=entity_objs["飞机"].id, target_entity_type_id=entity_objs["机场"].id, relation_name="起降于"))
    session.add(EntityRelation(source_entity_type_id=entity_objs["飞机"].id, target_entity_type_id=entity_objs["航空公司"].id, relation_name="归属于"))
    session.add(EntityRelation(source_entity_type_id=entity_objs["船舶"].id, target_entity_type_id=entity_objs["港口"].id, relation_name="停靠于"))
    session.add(EntityRelation(source_entity_type_id=entity_objs["飞机"].id, target_entity_type_id=entity_objs["船舶"].id, relation_name="协同作战"))
    session.add(EntityRelation(source_entity_type_id=entity_objs["船舶"].id, target_entity_type_id=entity_objs["船舶"].id, relation_name="编队"))

    # 实体-指标映射（飞机关联航空域指标，船舶关联海事域指标）
    await session.flush()
    aircraft_indicator_codes = ["D1-1-1", "D1-1-2", "D1-1-3"]
    ship_indicator_codes = ["D1-2-1", "D1-2-2", "D1-2-3"]

    from sqlalchemy import select as sel
    for code in aircraft_indicator_codes:
        result = await session.execute(sel(Indicator).where(Indicator.code == code))
        ind = result.scalar_one_or_none()
        if ind:
            session.add(EntityIndicatorMap(entity_type_id=entity_objs["飞机"].id, indicator_id=ind.id))

    for code in ship_indicator_codes:
        result = await session.execute(sel(Indicator).where(Indicator.code == code))
        ind = result.scalar_one_or_none()
        if ind:
            session.add(EntityIndicatorMap(entity_type_id=entity_objs["船舶"].id, indicator_id=ind.id))

    # ── 评估组 ──
    eval_group = EvaluationGroup(
        name="2026Q1竞品对比（m）",  # (m)标注为mock数据
        baseline_snapshot_id="BL-2026-01-001",
        is_default=True,
        is_archived=False,
        industry_profile_id=profile.id,
    )
    session.add(eval_group)
    await session.flush()

    # 获取产品ID
    products_result = await session.execute(sel(Product))
    products = {p.name: p for p in products_result.scalars().all()}

    # 关联产品到评估组
    for product in products.values():
        session.add(EvaluationGroupProduct(group_id=eval_group.id, product_id=product.id))
    await session.flush()

    # ── Mock实测值数据 ──
    # 获取所有指标
    indicators_result = await session.execute(sel(Indicator))
    all_indicators = list(indicators_result.scalars().all())

    # 为每个产品的每个指标生成mock数据
    # 旌旗数据略好，竞品数据略差，体现竞争力差异
    mock_configs = {
        "旌旗": {"base_ratio": 0.85, "variance": 0.10},      # 己方产品，整体较好
        "FlightAware": {"base_ratio": 0.70, "variance": 0.15},  # 竞品A
        "RadarBox": {"base_ratio": 0.65, "variance": 0.18},     # 竞品B
    }

    for product_name, product in products.items():
        config = mock_configs.get(product_name, {"base_ratio": 0.60, "variance": 0.20})
        
        for ind in all_indicators:
            # 根据指标的天花板值或默认值生成mock数据
            if ind.normalization_method == "A" and ind.ceiling_value:
                # 方式A：基于天花板值生成
                if ind.direction == "正向":
                    # 正向指标：生成接近天花板的值
                    base = ind.ceiling_value * config["base_ratio"]
                    variance = ind.ceiling_value * config["variance"]
                    mock_value = max(0, base + random.uniform(-variance, variance))
                    mock_value = min(mock_value, ind.ceiling_value)  # 不超过天花板
                else:
                    # 逆向指标：生成较小的值（越小越好）
                    if ind.reverse_base:
                        # 基于反向基准值生成
                        base = ind.reverse_base * (1 - config["base_ratio"])
                        variance = ind.reverse_base * config["variance"]
                        mock_value = max(0, base + random.uniform(-variance, variance))
                    else:
                        mock_value = random.uniform(0, 50)
            else:
                # 方式B：相对排名，生成百分比或数量
                if "%" in (ind.ceiling_unit or ""):
                    mock_value = config["base_ratio"] * 100 + random.uniform(-15, 15)
                    mock_value = max(0, min(100, mock_value))
                else:
                    # 数量类指标
                    mock_value = random.randint(100, 10000) * config["base_ratio"]

            # 创建实测值记录
            mv = MeasuredValue(
                evaluation_group_id=eval_group.id,
                product_id=product.id,
                indicator_id=ind.id,
                measured_value=round(mock_value, 2),
                data_status="confirmed",
                collected_at=datetime.utcnow(),
                collector="系统（m）",  # (m)标注为mock数据
                note="Mock数据，仅供演示（m）",
            )
            session.add(mv)

    await session.commit()
