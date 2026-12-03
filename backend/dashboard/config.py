from __future__ import annotations

import os.path
import pathlib

import dynaconf
import pydantic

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

    @staticmethod
    def test_settings() -> AppConfig:
        cfg = dynaconf.Dynaconf(
            settings_files=[
                os.path.join(PROJECT_ROOT, "configs", "dashboard_tests.yaml")
            ],
            environments=False,
            load_dotenv=False,
        )
        return AppConfig.model_validate(cfg.to_dict())
