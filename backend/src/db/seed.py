from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext

from src.db.models import (
    IndustryProfile, User, Product, Dimension, SubDimension,
    Indicator, IndicatorBaseline, EntityType, EntityAttribute,
    EntityRelation, EntityIndicatorMap,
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

    # ── 一级维度 D1-D7 ──
    dims_data = [
        ("D1", "覆盖广度", 0.15, 1),
        ("D2", "信息深度", 0.20, 2),
        ("D3", "数据时效", 0.25, 3),
        ("D4", "数据准确性", 0.15, 4),
        ("D5", "数据一致性", 0.10, 5),
        ("D6", "数据可信度", 0.05, 6),
        ("D7", "用户感知价值", 0.10, 7),
    ]
    dims = {}
    for code, name, weight, order in dims_data:
        d = Dimension(code=code, name=name, weight=weight, industry_profile_id=profile.id, sort_order=order)
        session.add(d)
        await session.flush()
        dims[code] = d

    # ── 二级维度 + 三级指标 + 基线（D1 示例） ──
    sub_d1_1 = SubDimension(dimension_id=dims["D1"].id, code="D1-1", name="航空域覆盖", weight=0.5, sort_order=1)
    sub_d1_2 = SubDimension(dimension_id=dims["D1"].id, code="D1-2", name="海事域覆盖", weight=0.5, sort_order=2)
    session.add_all([sub_d1_1, sub_d1_2])
    await session.flush()

    indicators_data = [
        (sub_d1_1.id, "D1-1-1", "日跟踪飞机架次", "正向", 0.4, "日均跟踪飞机架次（去重）", "陈磊", 1, 200000, "FR24公开数据", "https://flightradar24.com", 300000, 210000, "FlightAware"),
        (sub_d1_1.id, "D1-1-2", "ADS-B地面站接入数", "正向", 0.35, "接入地面站数量", "苏涵", 2, 40000, "FR24公开数据", "https://flightradar24.com", None, None, None),
        (sub_d1_1.id, "D1-1-3", "数据源接入数量", "正向", 0.25, "已接入数据源数量", "林博", 3, 5, "内部评估", "", None, None, None),
        (sub_d1_2.id, "D1-2-1", "日跟踪船只数量", "正向", 0.4, "日均跟踪船只数（去重）", "陈磊", 1, 100000, "MT公开数据", "https://marinetraffic.com", 150000, None, None),
        (sub_d1_2.id, "D1-2-2", "地理覆盖范围", "正向", 0.35, "覆盖海域面积/全球海域面积 × 100%", "苏涵", 2, 100, "理论天花板", "", 100, None, None),
        (sub_d1_2.id, "D1-2-3", "AIS数据源接入数", "正向", 0.25, "已接入AIS数据源数量", "林博", 3, 5, "内部评估", "", None, None, None),
    ]

    for sub_id, code, name, direction, weight, method, owner, order, bl_val, bl_src, bl_url, ceiling, dyn_best, dyn_name in indicators_data:
        ind = Indicator(
            sub_dimension_id=sub_id, code=code, name=name, direction=direction,
            weight=weight, measurement_method=method, owner=owner, sort_order=order,
        )
        session.add(ind)
        await session.flush()

        bl = IndicatorBaseline(
            indicator_id=ind.id, baseline_value=bl_val, source_name=bl_src,
            source_url=bl_url, ceiling_value=ceiling,
            dynamic_best_value=dyn_best, dynamic_best_product_name=dyn_name,
            is_dynamic_best_active=dyn_best is not None,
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

    await session.commit()
