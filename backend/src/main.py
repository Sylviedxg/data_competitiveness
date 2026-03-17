from pycore.core import Logger, LoggerConfig, LogLevel, get_logger
from pycore.api import APIServer, APIConfig

from src.config import settings
from src.db.session import init_db, close_db, async_session
from src.db.seed import seed_data
from src.api.routes.auth import router as auth_router
from src.api.routes.products import router as products_router
from src.api.routes.indicators import router as indicators_router
from src.api.routes.evaluation_groups import router as eval_groups_router
from src.api.routes.entities import router as entities_router
from src.api.routes.datasources import router as datasources_router
from src.api.routes.data_entry import router as data_entry_router
from src.api.routes.d7 import router as d7_router
from src.api.routes.scores import router as scores_router
from src.api.routes.dashboard import router as dashboard_router
from src.api.routes.simulation import router as simulation_router
from src.api.routes.agents import router as agents_router

Logger.configure(LoggerConfig(level=LogLevel.DEBUG if settings.debug else LogLevel.INFO, app_name="dc-eval", json_format=False))
logger = get_logger()

server = APIServer(APIConfig(
    title="数据竞争力评估平台",
    version="1.0.0",
    host=settings.host,
    port=settings.port,
    debug=settings.debug,
    cors_origins=settings.cors_origin_list,
))


async def startup():
    logger.info("Initializing database...")
    await init_db()
    async with async_session() as session:
        await seed_data(session)
    logger.info("Database initialized and seeded")


server.on_startup(startup)
server.on_shutdown(close_db)

server.include_router(auth_router)
server.include_router(products_router)
server.include_router(indicators_router)
server.include_router(eval_groups_router)
server.include_router(entities_router)
server.include_router(datasources_router)
server.include_router(data_entry_router)
server.include_router(d7_router)
server.include_router(scores_router)
server.include_router(dashboard_router)
server.include_router(simulation_router)
server.include_router(agents_router)

app = server.app
