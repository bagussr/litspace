from dotenv import load_dotenv
from fastapi import FastAPI

from app.integrations.redis import redis_client
from app.models import engine, text
from app.routes import router as api_router
from app.utils.exceptions import CustomExceptiom
from app.utils.settings import Settings

settings = Settings()


async def lifespan(app: FastAPI):
    load_dotenv()
    if settings.ENV == "development":
        print(
            "⚠️ Running in development mode. Make sure to set ENV=production in production environments."
        )
    try:
        redis_client.ping()
        print("✅ Redis connected")
    except Exception as e:  # noqa: BLE001
        print("Redis startup failed: %s" % repr(e))  # noqa: UP031
        raise ConnectionError("Failed to connect to Redis")

    # Database
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Database connected")
    except Exception as e:  # noqa: BLE001
        print("Database startup failed: %s" % repr(e))  # noqa: UP031
        raise ConnectionError("Failed to connect to Database")

    yield


app = FastAPI(lifespan=lifespan)
exception = CustomExceptiom(app)

exception.init()

app.include_router(api_router)


@app.get("/")
def read_root():
    return {"Hello": "World"}
