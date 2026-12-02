import dotenv
import os
import uvicorn


if __name__ == "__main__":
    dotenv.load_dotenv()
    need_reload = bool(int(os.environ.get('HOT_RELOAD', '0')))
    uvicorn.run("backend.dashboard.app:app", host="0.0.0.0",
                port=8000, reload=need_reload)
