from __future__ import annotations
import dynaconf
import pydantic
import os.path
import pathlib


PROJECT_ROOT = pathlib.Path(__file__).parent.parent.parent


class AppConfig(pydantic.BaseModel):

    DATABASE_URL: str

    @staticmethod
    def from_settings() -> AppConfig:
        cfg = dynaconf.Dynaconf(
            settings_files=[os.path.join(
                PROJECT_ROOT, "configs", "dashboard.yaml")],
            environments=True,
            load_dotenv=True,
            envvar_prefix="DASHBOARD",
        )
        app_config = AppConfig.model_validate(cfg.to_dict())
        return app_config
